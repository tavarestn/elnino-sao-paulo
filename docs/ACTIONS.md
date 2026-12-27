# What the data say, what to expect, and what can be done

*A short brief for decision-makers, employers, schools and journalists. Figures come from this repository's
open data and code; outside facts are linked to their source.*

## 1. What the data say

| Finding | Number | Where it comes from |
|---|---|---|
| The 2026 El Niño is the strongest since 1950 | ONI +2.73 °C in Sep-Nov 2026 (previous record +2.59, 2015) | `data/processed/eventos_el_nino.csv` |
| Summers are getting hotter regardless of El Niño | About +2 extreme-heat days per summer per decade, in all six cities | `efeitos_tendencia_el_nino.csv` |
| A neutral summer today beats an El Niño summer of the past | 16 vs 11 extreme-heat days (six-city average) | `medias_por_fase_e_periodo.csv` |
| Warm nights rise with both warming and El Niño | Trend adds 13-23 per summer over 75 years; a strong El Niño adds 7-9 more | `efeitos_tendencia_el_nino.csv` |
| Strong El Niño brings wetter springs, not clearly wetter summers | Spring above the city median in 33 of 36 cases; summer 23 of 42 | `el_nino_forte_primavera.csv`, `el_nino_forte_verao.csv` |
| A few storms cause most blackout hours | Single days caused 42% (2023), 40% (2024) and 33% (2025) of the year's customer-hours without power in Enel SP's area | `energia_piores_dias.csv` |
| Storm season is October to December | 63% of blackout hours in 2023-2025 | `energia_por_mes.csv` |
| Weather is the main cause | About 80% of customer-hours: wind, trees, lightning | `energia_diario.csv` |
| Most of it is left out of the official indicator | About 70% fell on days that can be excluded ("expurgos") | `energia_diario.csv` |
| The official figure stayed flat while real hours tripled | Official DEC about 7 h per customer a year in 2020-2025; counting every cut, 6-9 h in 2020-2022 and 19-21 h in 2023-2025 | `energia_oficial_vs_real_por_ano.csv` |
| It is getting worse beyond the big storms | 48-57 million customer-hours a year in 2018-2021, 149-167 million in 2023-2025; even without each year's worst day, almost double | `energia_por_ano.csv` |
| Blackouts are very unequal | 101 hours per customer in Juquitiba vs 1-3 in central areas (2025) | `energia_por_area_ano.csv` |

## 2. What to expect this summer (December 2026 to February 2027)

- **El Niño will stay strong.** The WMO gives near-100% probability of El Niño through February 2027 and forecasts
  the Niño 3.4 anomaly near +3.7 °C for the season ([WMO, Dec 2026](https://wmo.int/ar/node/39321)).
- **More hot days and many more warm nights than the old normal.** For São Paulo city, the outlook in this
  repository (at an El Niño index of 2.5, the strongest summer on record) is about **24 extreme-heat days**
  (80% range 10 to 37) and **29 warm nights** (19 to 38), against 8 and 9 in a typical 1961-1990 summer.
  Other cities are in `perspectiva_proximo_verao.csv` and on the [interactive page](https://tavarestn.github.io/elnino-sao-paulo/en/).
- **Rain: no clear signal for the summer itself.** The El Niño rain effect in this region shows up in spring.
- **Read the outlook as odds, not a forecast.** Tested on every past summer, it beats a simple 30-year average by
  only 2-7%, because one summer depends on weather that cannot be forecast months ahead. Its ranges are honest:
  about 80% of past summers fell inside the 80% range. This summer's El Niño is also stronger than any in the
  record, so the outlook is an extrapolation.
- **Storm risk stays high into January.** October to December is the peak; January still carries about 7% of the
  year's blackout hours.

## 3. What can be done

### Governments

- **Turn the heat protocol on from the forecast.** São Paulo city adopted a heat protocol with five levels in 2025,
  following Rio de Janeiro, triggered from 32 °C, with class suspension and restrictions on outdoor events among the
  emergency measures ([BandNews FM, Feb 2025](https://www.band.com.br/bandnews-fm/noticias/sao-paulo-passa-a-adotar-protocolo-de-enfrentamento-ao-calor-extremo-202502210846)).
  With warm nights rising fastest, alerts should also consider night temperatures.
- **Limit outdoor work in the hottest hours.** During the 2025 European heatwave, more than half of Italy's regions
  banned outdoor work between 12:30 and 16:00 ([Euro Weekly News, Jul 2025](https://euroweeklynews.com/2025/07/02/italy-halts-outdoor-work-as-europe-gripped-by-record-temperatures/)).
- **Put cooling centres where the risk is.** A USP study found the elderly most affected by heat waves live in the
  city's outskirts ([Jornal da USP](https://jornal.usp.br/?p=703935)). The city already runs cooling tents for
  vulnerable people during heat operations ([Prefeitura de São Paulo](https://prefeitura.sp.gov.br/web/sampa-news/w/prefeitura-monta-tendas-para-oferecer-%C3%A1gua-e-frutas-%C3%A0-popula%C3%A7%C3%A3o-mais-vulner%C3%A1vel-a-partir-deste-s%C3%A1bado)).
- **Make tree pruning a winter job.** Most blackout hours come in October to December, so pruning near the network
  has to be finished by September. In December 2025 the city said the utility had done 11% of the 282,271 prunings
  promised for the year, while the utility reported far more ([eixos](https://eixos.com.br/?p=413027),
  [Band](https://www.band.com.br/nacional/brasil/sob-risco-de-perder-concessao-enel-diz-que-investira-em-rede-subterranea));
  publishing pruning by area, as open data, would settle that kind of dispute.

### Schools

- **Have a heat-day plan:** earlier hours, physical education in the morning, remote classes on the worst days.
  France closed nearly 1,900 schools during the 2025 heatwave ([RTÉ, Jul 2025](https://www.rte.ie/news/europe/2025/0701/1521189-heatwave-europe)).
- **Cool the hottest buildings first.** Almost a third of children in Brazil's 27 state capitals study in schools
  located in areas several degrees hotter than their city ([Agência Pública, Feb 2025](https://apublica.org/2025/02/calor-nas-escolas-25-milhoes-de-criancas-estudam-em-locais-3c-mais-quentes-que-as-cidades/)).

### Employers

- **Remote or hybrid work on heat and storm alert days** for jobs that allow it.
- **Move outdoor and warehouse work to cooler hours,** with water, shade and breaks.
- **Plan for blackouts in October to December:** backup power for critical equipment and a rule for sending staff
  home before a forecast storm.

### The utility and the regulator

- **Report the full number.** Publish customer-hours with and without exclusions, side by side, by area. In 2023-2025
  the official indicator showed about a third of the hours customers actually lost.
- **Invest where the hours are.** The area table ranks every part of the concession by hours lost per customer.
- **Pre-position crews on high-gust forecasts.** ANEEL data show the utility's average emergency response time rose
  from 9.13 hours in 2019 to 12.21 hours in 2024 ([InfoMoney](https://www.infomoney.com.br/?p=3137480)).

### Everyone

- Check on older relatives and neighbours, especially through hot nights.
- If your area loses power often, prepare: medicines that need cold storage, phone charging, water if your building pumps it.
- Sign up for Defesa Civil alerts by SMS (40199) and call 199 in an emergency.

## 4. What this project cannot say

- It does not measure deaths, hospital visits or school days lost. Those data exist in health and education
  systems and would be the next step.
- Weather comes from the ERA5 reanalysis, not from official stations; it smooths local storms and underestimates gusts.
- Water shortages are missing because they are not published. See the
  [access-to-information request](PEDIDO_LAI_SABESP.md).
