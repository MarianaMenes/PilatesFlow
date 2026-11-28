-- PilatesFlow - dados de exemplo para a demonstracao
-- As datas usam CURRENT_DATE, entao rode o criar_banco.py perto do dia da apresentacao.
-- A senha fica como PENDENTE aqui; o criar_banco.py troca pela SENHA_DEMO do .env.

-- Usuarios (ids 1 a 8)
INSERT INTO usuario (nome, email, senha_hash, perfil, periodo) VALUES
('Administrador', 'admin@pilatesflow.com',   'PENDENTE', 'admin',     NULL),
('Ana Souza',     'ana@pilatesflow.com',     'PENDENTE', 'instrutor', 'manha'),
('Bruno Lima',    'bruno@pilatesflow.com',   'PENDENTE', 'instrutor', 'manha'),
('Juliana Costa', 'juliana@pilatesflow.com', 'PENDENTE', 'instrutor', 'tarde'),
('Rafael Alves',  'rafael@pilatesflow.com',  'PENDENTE', 'instrutor', 'tarde'),
('Carla Mendes',  'carla@email.com',         'PENDENTE', 'aluno',     NULL),
('Diego Rocha',   'diego@email.com',         'PENDENTE', 'aluno',     NULL),
('Elisa Martins', 'elisa@email.com',         'PENDENTE', 'aluno',     NULL);

-- Turmas: de 7 dias atras ate 14 dias para frente, so de segunda a sexta.
-- Manha: 07:00 ate 10:30 (Ana e Bruno). Tarde: 14:00 ate 18:30 (Juliana e Rafael).
-- Cada aula dura 30 minutos. Ana e Juliana dao Solo; Bruno e Rafael dao Aparelhos.
INSERT INTO turma (nome, instrutor_id, data, horario, duracao_min, capacidade)
SELECT
    CASE WHEN u.id IN (2, 4) THEN 'Pilates Solo' ELSE 'Pilates Aparelhos' END,
    u.id,
    dia::date,
    hora::time,
    30,
    CASE WHEN u.id IN (2, 4) THEN 6 ELSE 4 END
FROM generate_series(CURRENT_DATE - 7, CURRENT_DATE + 14, INTERVAL '1 day') AS dia
CROSS JOIN generate_series(TIMESTAMP '2000-01-01 07:00', TIMESTAMP '2000-01-01 18:30', INTERVAL '30 minutes') AS hora
CROSS JOIN usuario u
WHERE u.perfil = 'instrutor'
  AND EXTRACT(ISODOW FROM dia) BETWEEN 1 AND 5   -- 1 = segunda ... 5 = sexta
  AND (   (u.periodo = 'manha' AND hora::time BETWEEN '07:00' AND '10:30')
       OR (u.periodo = 'tarde' AND hora::time BETWEEN '14:00' AND '18:30'))
ORDER BY dia, hora, u.id;

-- Planos que o estudio vende (ids 1 a 3)
INSERT INTO plano (nome, aulas_total, valor, validade_dias) VALUES
('Mensal 4 aulas',  4,  180.00, 30),
('Mensal 8 aulas',  8,  320.00, 30),
('Mensal 12 aulas', 12, 450.00, 30);

-- Pacotes dos alunos (ids 1 a 3). aulas_usadas e calculado no final.
INSERT INTO pacote (aluno_id, plano_id, nome, aulas_total, valor, data_inicio, data_fim) VALUES
(6, 2, 'Mensal 8 aulas',  8,  320.00, CURRENT_DATE - 10, CURRENT_DATE + 20),
(7, 1, 'Mensal 4 aulas',  4,  180.00, CURRENT_DATE - 10, CURRENT_DATE + 20),
(8, 3, 'Mensal 12 aulas', 12, 450.00, CURRENT_DATE - 10, CURRENT_DATE + 20);

-- Historico: Carla fez as 2 ultimas aulas das 8h com a Ana
INSERT INTO agendamento (aluno_id, turma_id, pacote_id)
SELECT 6, id, 1 FROM turma
WHERE instrutor_id = 2 AND horario = '08:00'
  AND data IN (SELECT DISTINCT data FROM turma WHERE data < CURRENT_DATE ORDER BY data DESC LIMIT 2);

-- Historico: Diego marcou a ultima aula das 8h com o Bruno (e faltou)
INSERT INTO agendamento (aluno_id, turma_id, pacote_id)
SELECT 7, id, 2 FROM turma
WHERE instrutor_id = 3 AND horario = '08:00'
  AND data = (SELECT MAX(data) FROM turma WHERE data < CURRENT_DATE);

-- Presencas das aulas que ja passaram (Carla veio, Diego faltou)
INSERT INTO presenca (agendamento_id, presente)
SELECT a.id, CASE WHEN a.aluno_id = 6 THEN TRUE ELSE FALSE END
FROM agendamento a
JOIN turma t ON t.id = a.turma_id
WHERE t.data < CURRENT_DATE;

-- "Dia da aula": hoje, ou o proximo dia util se hoje for fim de semana.
-- Os instrutores Ana (07:00) e Juliana (14:00) tem alunos para marcar presenca.
INSERT INTO agendamento (aluno_id, turma_id, pacote_id)
SELECT aluno.id, t.id, aluno.pacote
FROM (VALUES (6, 1), (7, 2), (8, 3)) AS aluno(id, pacote)
JOIN turma t ON t.instrutor_id = 2 AND t.horario = '07:00'
WHERE t.data = (SELECT MIN(data) FROM turma WHERE data >= CURRENT_DATE);

INSERT INTO agendamento (aluno_id, turma_id, pacote_id)
SELECT aluno.id, t.id, aluno.pacote
FROM (VALUES (6, 1), (8, 3)) AS aluno(id, pacote)
JOIN turma t ON t.instrutor_id = 4 AND t.horario = '14:00'
WHERE t.data = (SELECT MIN(data) FROM turma WHERE data >= CURRENT_DATE);

-- Cada agendamento ativo gasta uma aula do pacote
UPDATE pacote p SET aulas_usadas = (
    SELECT COUNT(*) FROM agendamento a
    WHERE a.pacote_id = p.id AND (a.status = 'agendado' OR a.perdeu_aula)
);
