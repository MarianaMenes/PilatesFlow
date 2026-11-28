-- PilatesFlow - dados de exemplo para a demonstracao
-- As datas usam CURRENT_DATE, entao sempre tem aula "hoje" e nos proximos dias.
-- A senha fica como PENDENTE aqui; o criar_banco.py troca pela SENHA_DEMO do .env.

-- Usuarios (ids 1 a 6)
INSERT INTO usuario (nome, email, senha_hash, perfil) VALUES
('Administrador',  'admin@pilatesflow.com',  'PENDENTE', 'admin'),
('Ana Souza',      'ana@pilatesflow.com',    'PENDENTE', 'instrutor'),
('Bruno Lima',     'bruno@pilatesflow.com',  'PENDENTE', 'instrutor'),
('Carla Mendes',   'carla@email.com',        'PENDENTE', 'aluno'),
('Diego Rocha',    'diego@email.com',        'PENDENTE', 'aluno'),
('Elisa Martins',  'elisa@email.com',        'PENDENTE', 'aluno');

-- Turmas (ids 1 a 10)
INSERT INTO turma (nome, instrutor_id, data, horario, capacidade) VALUES
-- passadas (para ter historico)
('Pilates Solo',        2, CURRENT_DATE - 3, '08:00', 6),
('Pilates Aparelhos',   3, CURRENT_DATE - 2, '18:00', 4),
-- hoje (para o instrutor marcar presenca)
('Pilates Solo',        2, CURRENT_DATE,     '07:00', 6),
('Pilates Aparelhos',   2, CURRENT_DATE,     '19:00', 4),
('Pilates Gestante',    3, CURRENT_DATE,     '10:00', 3),
-- proximos dias (para o aluno agendar)
('Pilates Solo',        2, CURRENT_DATE + 1, '08:00', 6),
('Pilates Aparelhos',   3, CURRENT_DATE + 1, '18:00', 4),
('Pilates Funcional',   2, CURRENT_DATE + 2, '09:00', 5),
('Pilates Gestante',    3, CURRENT_DATE + 3, '10:00', 3),
('Pilates Aparelhos',   2, CURRENT_DATE + 4, '19:00', 2);

-- Pacotes dos alunos
INSERT INTO pacote (aluno_id, nome, aulas_total, aulas_usadas, valor, data_inicio, data_fim) VALUES
(4, 'Mensal 8 aulas',  8, 3, 320.00, CURRENT_DATE - 10, CURRENT_DATE + 20),
(5, 'Mensal 4 aulas',  4, 2, 180.00, CURRENT_DATE - 5,  CURRENT_DATE + 25),
(6, 'Mensal 12 aulas', 12, 1, 450.00, CURRENT_DATE - 2, CURRENT_DATE + 28);

-- Agendamentos (cada um gasta 1 aula do pacote)
INSERT INTO agendamento (aluno_id, turma_id, pacote_id, status) VALUES
(4, 1, 1, 'agendado'),   -- Carla, aula passada
(4, 2, 1, 'agendado'),   -- Carla, aula passada
(5, 2, 2, 'agendado'),   -- Diego, aula passada
(4, 4, 1, 'agendado'),   -- Carla, hoje 19h
(5, 4, 2, 'agendado'),   -- Diego, hoje 19h
(6, 3, 3, 'agendado');   -- Elisa, hoje 7h

-- Presencas das aulas que ja passaram
INSERT INTO presenca (agendamento_id, presente) VALUES
(1, TRUE),
(2, TRUE),
(3, FALSE);
