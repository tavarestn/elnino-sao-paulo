# Dicionário de dados

Todos os arquivos de `data/processed` são gerados por `scripts/build.py` a partir de `data/raw`.
O teste `tests/test_dictionary.py` falha se aparecer uma coluna sem descrição aqui.

Termos usados em várias tabelas:

- **ONI**: Índice Oceânico Niño da NOAA, anomalia da temperatura do mar no Pacífico central (região Niño 3.4), média de 3 meses, em °C.
- **Fase**: `El Niño` se ONI ≥ +0,5; `La Niña` se ONI ≤ -0,5; `Neutro` no meio.
- **Estação**: `DJF` = verão (dezembro a fevereiro, contado no ano de janeiro); `SON` = primavera (setembro a novembro).
- **Base 1961-1990**: o período usado como régua para definir o que é extremo em cada cidade.

## data/processed/oni.csv

| Coluna | Descrição |
|---|---|
| `date` | Primeiro dia do mês central da estação de 3 meses |
| `season` | Estação de 3 meses no padrão da NOAA (DJF, JFM, ... NDJ) |
| `year` | Ano como a NOAA registra (DJF leva o ano de janeiro) |
| `oni` | Anomalia em °C |

## data/processed/estacoes_por_cidade.csv

| Coluna | Descrição |
|---|---|
| `city` | Cidade (ponto da grade ERA5 mais próximo do centro) |
| `season` | `DJF` ou `SON` |
| `year` | Ano da estação |
| `days` | Dias com dado na estação (só entram estações com 89 dias ou mais) |
| `rain` | Chuva total da estação, em mm |
| `tmax` | Média das máximas diárias, em °C |
| `tmin` | Média das mínimas diárias, em °C |
| `hot_days` | Dias de calor extremo: máxima acima do percentil 90 da mesma estação em 1961-1990, na cidade |
| `warm_nights` | Noites abafadas: mínima acima do percentil 90 da mesma estação em 1961-1990, na cidade |
| `heavy_rain_days` | Dias de chuva forte: chuva acima do percentil 99 de todos os dias de 1961-1990, na cidade |
| `rainy_days` | Dias com pelo menos 1 mm de chuva |
| `oni` | ONI da mesma estação |
| `phase` | Fase do ENSO pela regra acima |

## data/processed/efeitos_tendencia_el_nino.csv

Uma regressão por cidade, estação e indicador: indicador = a + b·ano + c·ONI.

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `DJF` ou `SON` |
| `indicator` | Nome da coluna de `estacoes_por_cidade.csv` usada como resposta |
| `n_years` | Número de anos na regressão |
| `trend_per_decade` | Tendência por década, com o ONI fixo |
| `trend_low` | Limite inferior do intervalo de 95% da tendência |
| `trend_high` | Limite superior do intervalo de 95% da tendência |
| `trend_p` | p-valor da tendência |
| `per_oni` | Variação por +1 °C de ONI, com a tendência fixa |
| `per_oni_low` | Limite inferior do intervalo de 95% do efeito do ONI |
| `per_oni_high` | Limite superior do intervalo de 95% do efeito do ONI |
| `per_oni_p` | p-valor do efeito do ONI |
| `r2` | Parcela da variação explicada pelos dois juntos |

## data/processed/medias_por_fase_e_periodo.csv

| Coluna | Descrição |
|---|---|
| `season` | `DJF` ou `SON` |
| `city` | Cidade |
| `era` | Primeira metade da série (até 1988) ou segunda (1989 em diante) |
| `phase` | Fase do ENSO |
| `rain` | Média da chuva total, em mm |
| `tmax` | Média da máxima média, em °C |
| `hot_days` | Média de dias de calor extremo |
| `warm_nights` | Média de noites abafadas |
| `heavy_rain_days` | Média de dias de chuva forte |
| `rainy_days` | Média de dias com chuva |

## data/processed/eventos_el_nino.csv

Regra da NOAA: pelo menos 5 estações seguidas com ONI ≥ +0,5.

| Coluna | Descrição |
|---|---|
| `start` | Mês central da primeira estação do evento |
| `end` | Mês central da última estação (ou a mais recente, se ainda em curso) |
| `peak_oni` | Maior ONI do evento |
| `peak_season` | Estação do pico |
| `ongoing` | `True` se o evento ainda está acontecendo no último dado |

## data/processed/primavera_2026_ranking.csv

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `SON` |
| `year` | Ano da primavera |
| `oni` | ONI de set-nov |
| `n_years` | Primaveras na série da cidade |
| `rain` | Chuva total, em mm |
| `rain_rank` | Posição desde 1950 (1 = maior) |
| `tmax` | Máxima média, em °C |
| `tmax_rank` | Posição |
| `hot_days` | Dias de calor extremo |
| `hot_days_rank` | Posição |
| `warm_nights` | Noites abafadas |
| `warm_nights_rank` | Posição |
| `heavy_rain_days` | Dias de chuva forte |
| `heavy_rain_days_rank` | Posição |
| `rainy_days` | Dias com chuva |
| `rainy_days_rank` | Posição |

## data/processed/el_nino_forte_primavera.csv

Também vale para `data/processed/el_nino_forte_verao.csv`, que faz o mesmo para o verão.

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `SON` ou `DJF` |
| `indicator` | Indicador comparado (`rain`) |
| `median` | Mediana da cidade nessa estação |
| `strong_years` | Anos com El Niño forte (ONI ≥ 1,5) na estação |
| `n_strong` | Quantos são |
| `n_above_median` | Quantos ficaram acima da mediana |
| `strong_mean` | Média do indicador nesses anos |

## data/processed/el_nino_forte_verao.csv

Mesmas colunas da tabela anterior: `city`, `season`, `indicator`, `median`, `strong_years`, `n_strong`,
`n_above_median`, `strong_mean`. A primavera exclui o ano mais recente; o verão usa todos os anos.

## data/processed/summary.json

Os números citados no README: data do último dado, último ONI, os maiores El Niños, o ranking da última
primavera, as contagens de El Niño forte acima da mediana e os dias de calor por fase e período.

## Falta de luz (Enel SP, dados da ANEEL)

Termos: **clientes-hora** = clientes sem luz × horas até a energia voltar, somados. **Clima** = interrupções cuja
causa registrada é vento, árvore ou vegetação, descarga atmosférica, inundação ou alagamento. **Expurgada** =
interrupção que a regra da ANEEL permite tirar do indicador oficial (dia crítico, emergência e outras). Só entram
interrupções não programadas.

## data/processed/energia_diario.csv

| Coluna | Descrição |
|---|---|
| `data` | Dia (início da interrupção) |
| `chuva_mm` | Chuva do dia no centro de São Paulo, ERA5 |
| `rajada_kmh` | Rajada máxima do dia, ERA5 (subestima rajadas fortes) |
| `tmax` | Máxima do dia, °C |
| `interrupcoes` | Número de interrupções que começaram no dia |
| `clientes_horas` | Clientes-hora sem luz das interrupções que começaram no dia |
| `clientes_horas_clima` | Parte com causa climática |
| `clientes_horas_expurgadas` | Parte que pode ser tirada do indicador oficial |
| `maior_interrupcao_clientes` | Clientes atingidos pela maior interrupção do dia |

## data/processed/energia_por_area_ano.csv

| Coluna | Descrição |
|---|---|
| `conjunto_id` | Código do conjunto elétrico na ANEEL |
| `conjunto` | Nome do conjunto (em geral o bairro ou a cidade atendida) |
| `ano` | Ano |
| `clientes` | Clientes do conjunto naquele ano |
| `clientes_horas` | Clientes-hora sem luz no ano |
| `horas_por_cliente` | Horas sem luz de um cliente típico no ano, contando os expurgos |
| `parcela_clima` | Parte dos clientes-hora com causa climática |
| `parcela_expurgada` | Parte que pode ser tirada do indicador oficial |
| `mediana_minutos_100_mais` | Duração mediana, em minutos, das interrupções que atingiram 100 clientes ou mais |

## data/processed/energia_piores_dias.csv

Os 10 dias com mais clientes-hora sem luz. Mesmas colunas de `energia_diario.csv`, mais:

| Coluna | Descrição |
|---|---|
| `ano` | Ano do dia |
| `parcela_do_ano` | Parte dos clientes-hora do ano inteiro que caiu nesse dia |

## data/processed/energia_por_rajada.csv

| Coluna | Descrição |
|---|---|
| `faixa` | Faixa de rajada máxima do dia, km/h |
| `dias` | Dias nessa faixa |
| `mediana` | Clientes-hora sem luz num dia típico da faixa |
| `media` | Média de clientes-hora (puxada pelos piores dias) |

## O que esperar (perspectiva e teste de acerto)

## data/processed/perspectiva_proximo_verao.csv

Estimativa para o próximo verão, com a mesma regressão de `efeitos_tendencia_el_nino.csv`, em vários cenários de El Niño.

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `DJF` |
| `year` | Ano do verão (o de janeiro) |
| `oni` | Cenário de força do El Niño, em °C |
| `indicator` | Indicador estimado |
| `expected` | Valor central |
| `low80` | Limite inferior da faixa de 80% |
| `high80` | Limite superior da faixa de 80% |
| `extrapolated` | `True` se o cenário passa do maior ONI já visto nessa estação (a reta pode não valer) |
| `max_oni_observed` | Maior ONI observado nessa estação desde 1950 |

## data/processed/perspectiva_teste_de_acerto.csv

Cada estação passada é prevista sem que o modelo a veja, e o erro é comparado com um palpite simples: a média dos 30 anos anteriores.

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `DJF` ou `SON` |
| `indicator` | Indicador |
| `seasons_tested` | Estações testadas |
| `model_mae` | Erro médio do modelo (em módulo) |
| `naive_mae` | Erro médio do palpite simples |
| `skill` | Ganho do modelo sobre o palpite simples (0 = nenhum, 0,10 = 10% menos erro) |
| `share_inside_80` | Parte das estações que caiu dentro da faixa de 80% (o ideal é perto de 0,8) |

## data/processed/verao_el_nino_forte_analogos.csv

Verões passados com El Niño forte (ONI ≥ 1,5), para comparar com o atual.

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `DJF` |
| `year` | Ano |
| `oni` | ONI daquele verão |
| `indicator` | Indicador |
| `observed` | Valor observado |
| `above_trend` | Quanto ficou acima (ou abaixo) do que a tendência sozinha daria naquele ano |

## data/processed/energia_por_mes.csv

| Coluna | Descrição |
|---|---|
| `mes` | Mês (1 a 12) |
| `parcela` | Parte das horas sem luz do período que caiu nesse mês |

## data/processed/energia_por_ano.csv

| Coluna | Descrição |
|---|---|
| `ano` | Ano |
| `clientes_horas` | Clientes-hora sem luz no ano (não programadas) |
| `clima` | Parte com causa climática |
| `expurgadas` | Parte que pode ser tirada do indicador oficial |
| `interrupcoes` | Número de interrupções |
| `pior_dia` | Clientes-hora do pior dia do ano |
| `meses` | Meses com dados (12 = ano completo) |
| `sem_o_pior_dia` | Total do ano sem o pior dia |

## data/processed/energia_oficial_vs_real.csv

O DEC oficial vem do arquivo de indicadores de continuidade da ANEEL (soma dos 12 meses).

| Coluna | Descrição |
|---|---|
| `conjunto_id` | Código do conjunto elétrico |
| `conjunto` | Nome do conjunto |
| `ano` | Ano |
| `meses` | Meses com DEC oficial publicado |
| `clientes` | Clientes do conjunto |
| `dec_oficial` | DEC oficial: horas sem luz por cliente, depois dos expurgos |
| `horas_por_cliente` | Todas as horas sem luz por cliente, pelos registros de interrupção |
| `horas_fora_do_oficial` | Diferença entre as duas |

## data/processed/energia_oficial_vs_real_por_ano.csv

| Coluna | Descrição |
|---|---|
| `ano` | Ano |
| `oficial` | DEC oficial médio, ponderado pelos clientes de cada área |
| `real` | Horas sem luz por cliente contando tudo, mesma ponderação |
| `meses` | Meses com dados |

## data/processed/limites_calor_por_cidade.csv

Os valores exatos que definem "calor extremo" e "noite abafada" em cada cidade, para aplicar a dias novos.

| Coluna | Descrição |
|---|---|
| `city` | Cidade |
| `season` | `DJF` ou `SON` |
| `hot_day_above` | Máxima acima da qual o dia conta como de calor extremo, °C |
| `warm_night_above` | Mínima acima da qual a noite conta como abafada, °C |
