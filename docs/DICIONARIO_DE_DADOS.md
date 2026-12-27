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
