# Registro de mudanças

Mudanças nos dados, nos métodos e erros corrigidos. As atualizações semanais de dados não entram aqui.

## 0.4.0 (dezembro de 2026)

- Falta de luz desde 2018 (antes, 2023) e comparação com o DEC oficial da ANEEL: em 2020-2021 as duas contas batem; de 2023 em diante o oficial ficou em cerca de 7 horas e o real foi a cerca de 20.
- Painel dos próximos 7 dias na página em inglês, com as réguas de calor de cada cidade e aviso de vento.
- Imagem de prévia para compartilhar o link.
- A página principal em português também ficou interativa, igual à versão em inglês.
- Pedido de acesso à informação atualizado: a ARSESP recebe os registros de cada falta de água (sistema SAFI) mas publica só dados agregados.
- Correção: até 2022 a causa da interrupção vinha separada por " - "; antes ela era lida vazia nesses anos.

## 0.3.0 (dezembro de 2026)

- Página interativa em inglês (`docs/en/`): explorar cidade, estimar o verão com a força do El Niño, buscar a área de luz.
- Perspectiva do próximo verão com faixa de 80%, teste de acerto em todos os verões passados e verões análogos.
- Guia de ações em inglês com fontes (`docs/ACTIONS.md`).

## 0.2.0 (dezembro de 2026)

- Falta de luz na área da Enel SP, com os registros de interrupção da ANEEL de 2023 em diante, cruzados com chuva e vento.
- Cidades passam a ficar em `config/cidades.csv`, para qualquer pessoa adicionar uma.
- Guia de metodologia para leigos, guia de contribuição e modelos de issue.
- Linhas repetidas nos arquivos de 2025 da ANEEL são removidas antes das contas.

## 0.1.0 (dezembro de 2026)

- Primeira versão: El Niño (ONI da NOAA) e clima diário (ERA5) de 6 cidades paulistas desde 1950.
