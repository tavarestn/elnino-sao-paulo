# El Niño ou aquecimento? O clima de São Paulo em dados

![tests](https://github.com/tavarestn/elnino-sao-paulo/actions/workflows/ci.yml/badge.svg)
![atualização semanal](https://github.com/tavarestn/elnino-sao-paulo/actions/workflows/update.yml/badge.svg)
![dados](https://img.shields.io/badge/dados-NOAA%20·%20ERA5%20·%20ANEEL-0d2619)
![contribuições](https://img.shields.io/badge/contribuições-bem--vindas-c5f03a)

**O El Niño de 2026 é o mais forte desde 1950. Este repositório mede, com 76 anos de dados abertos, o que
ele de fato muda no calor e na chuva de seis cidades paulistas, o que já vinha mudando sem ele, e quem fica
sem luz quando o tempo fecha.**

> *English summary: the 2026 El Niño is the strongest since 1950 (ONI +2.73 °C in Sep-Nov). Using NOAA's
> index and ERA5 daily weather for six cities in São Paulo state since 1950, this project separates what
> El Niño adds from the long-term warming trend. Strong El Niños bring wetter springs; summer heat is
> driven mostly by the trend. Data and charts update every week.*

| | |
|---|---|
| **Pergunta** | O calor e a chuva extrema em São Paulo são culpa do El Niño, ou do aquecimento de fundo? |
| **Método** | Índice Oceânico Niño (ONI) da NOAA cruzado com o clima diário de 6 cidades desde 1950, por estação do ano. Uma regressão separa a tendência de longo prazo do efeito do El Niño. |
| **Resultado** | El Niño forte deixa a primavera mais chuvosa (33 de 36 casos). No calor do verão pesa mais o aquecimento: hoje, um verão neutro tem mais dias de calor extremo que um verão de El Niño antes de 1989. |
| **Ver** | [Página interativa](https://tavarestn.github.io/elnino-sao-paulo/) · [interactive page in English](https://tavarestn.github.io/elnino-sao-paulo/en/) · [o que esperar e o que fazer (EN)](docs/ACTIONS.md) · dados em `data/processed/` · [dicionário de dados](docs/DICIONARIO_DE_DADOS.md) |
| **Falta de luz** | Na área da Enel SP, as horas sem luz triplicaram desde 2023 enquanto o indicador oficial ficou parado em cerca de 7 horas por cliente. Um único temporal chega a 40% das horas de um ano, e um cliente de Juquitiba ficou 101 horas sem luz em 2025, contra 1 hora no Brigadeiro. |
| **Atualização** | Toda segunda-feira o próprio GitHub baixa os dias novos, refaz as contas e os gráficos. |

## O que os dados mostram

![El Niño histórico](docs/figures/01_el_nino_historico.png)

**1. Este El Niño é recorde.** O ONI chegou a **+2,73 °C** em set-nov de 2026, acima de 2015 (+2,59),
1997 (+2,37) e 1982-83 (+2,14). É o maior valor da série, que começa em 1950.

![Primavera e El Niño](docs/figures/02_primavera_chuva_el_nino.png)

**2. Na chuva, o El Niño pesa na primavera.** Nas primaveras com El Niño forte (ONI ≥ 1,5) antes de 2026,
choveu acima da mediana da cidade em **33 de 36 casos**. No verão o sinal some: 23 de 42, quase cara ou coroa.

![Dias com chuva](docs/figures/03_primavera_dias_com_chuva.png)

**3. A primavera de 2026 foi fora da curva, mesmo para um El Niño.** Pela reanálise ERA5:

| Cidade | Chuva set-nov 2026 | Mediana | Posição desde 1950 | Dias com chuva | Posição |
|---|---|---|---|---|---|
| São Paulo | 715 mm | 366 mm | 1ª | 66 | 1ª |
| Santos | 837 mm | 478 mm | 1ª | 75 | 1ª |
| São José dos Campos | 731 mm | 336 mm | 1ª | 67 | 1ª |
| Presidente Prudente | 584 mm | 310 mm | 2ª | 57 | 1ª |
| Campinas | 613 mm | 373 mm | 3ª | 63 | 1ª |
| Ribeirão Preto | 459 mm | 363 mm | 16ª | 58 | 4ª |

O que marcou foi a **chuva quase diária**, não um único temporal: o número de dias com chuva forte não foi recorde.

![Calor por período](docs/figures/04_calor_verao_por_periodo.png)

**4. No calor, o aquecimento pesa mais que o El Niño.** Na média das seis cidades, um verão neutro de
1989 a 2026 teve **16 dias de calor extremo**, mais que um verão com El Niño de 1951 a 1988 (11).
Os verões com El Niño de agora têm 18.

![Aquecimento contra El Niño](docs/figures/05_aquecimento_vs_el_nino.png)

**5. Noites abafadas: os dois empurram para cima.** Separando os efeitos, a tendência de 75 anos acrescentou
de 13 a 23 noites abafadas por verão, conforme a cidade, e um El Niño forte soma mais 7 a 9. Nos dias de
calor extremo, o El Niño soma só de 1 a 4. Em São Paulo, a máxima média do verão sobe **0,18 °C por década**.

**Em uma frase:** o El Niño explica bem por que esta primavera choveu tanto, mas o calor que vem crescendo
há décadas não depende dele. O verão 2026/27 junta as duas coisas: tendência de aquecimento e o El Niño mais forte da série.

## Falta de luz: quem sofre quando o tempo fecha

Cruzando cada interrupção de energia registrada pela ANEEL na área da Enel SP (24 municípios, 8 milhões de clientes)
com o tempo do mesmo dia:

![Temporais](docs/figures/06_luz_temporais.png)

**6. Poucos dias concentram quase tudo.** Os temporais de 03/11/2023, 11/10/2024 e 10/12/2025 responderam, cada um,
por 42%, 40% e 33% das horas sem luz do seu ano inteiro.

![Vento](docs/figures/08_luz_vento.png)

**7. Vento e árvores são a causa principal.** Cerca de **80%** dos clientes-hora sem luz de 2023 a 2025 têm causa
registrada como vento, árvore ou raio. Num dia com rajadas acima de 60 km/h, a mediana de horas sem luz é mais de
10 vezes a de um dia calmo.

![Áreas](docs/figures/07_luz_por_area.png)

**8. A periferia e a franja verde ficam muito mais tempo no escuro.** Em 2025, um cliente típico de Juquitiba
ficou **101 horas** sem luz; de Parelheiros, 61; de Caucaia (Cotia), 59. No Centro foram 3, no Brigadeiro, 1.
Uma explicação provável, que estes dados sozinhos não provam: são áreas com rede aérea mais longa, mais árvores
perto dos fios e mais distantes das equipes.

![Oficial x real](docs/figures/09_luz_oficial_vs_real.png)

**9. O indicador oficial ficou parado enquanto as horas sem luz triplicaram.** Em 2020 e 2021, somar todas as
interrupções dá quase exatamente o DEC oficial da ANEEL (7,3 contra 7,5 horas por cliente), o que confirma que as duas
contas medem a mesma coisa. De 2023 em diante, o DEC oficial ficou perto de **7 horas** por ano, enquanto as horas
que o cliente realmente passou sem luz foram para cerca de **20**.

![Por ano](docs/figures/10_luz_por_ano.png)

**10. Está piorando, e não só por causa dos temporais.** A área da Enel SP passou de 48 a 57 milhões de clientes-hora
sem luz por ano (2018-2021) para 149 a 167 milhões (2023-2025). Mesmo tirando o pior dia de cada ano, o total quase
dobrou. Em 2026, até outubro, o ano voltou ao nível antigo: a primavera mais chuvosa da série não trouxe um grande
vendaval, mais um sinal de que é o vento, e não a chuva, que derruba a rede.

**11. A maior parte não entra no indicador oficial.** Cerca de **70%** dessas horas sem luz caíram em dias que a
regra da ANEEL permite tirar do indicador usado para as metas da distribuidora e as compensações aos clientes (os "expurgos" de dias críticos e emergências).
O cliente ficou sem luz do mesmo jeito. A tabela por área está em `data/processed/energia_por_area_ano.csv`.

> Falta de água: a Sabesp não publica em dados abertos onde e por quanto tempo faltou água. A ARSESP recebe esses
> registros, mas só divulga relatórios anuais e painéis agregados. Deixamos pronto um
> [pedido pela Lei de Acesso à Informação](docs/PEDIDO_LAI_SABESP.md) para quem quiser ajudar a abrir a base completa.

## O que esperar deste verão e o que fazer

A [página interativa](https://tavarestn.github.io/elnino-sao-paulo/) ([em inglês](https://tavarestn.github.io/elnino-sao-paulo/en/)) deixa escolher a cidade e a força
do El Niño e mostra a faixa esperada para o verão de dezembro de 2026 a fevereiro de 2027. Para São Paulo, com o
El Niño mais forte já visto num verão, a estimativa é de **24 dias de calor extremo** (faixa de 80%: 10 a 37) e
**29 noites abafadas** (19 a 38), contra 8 e 9 num verão típico de 1961-1990.

Testado em cada verão passado, o modelo erra quase tanto quanto uma média simples dos 30 anos anteriores, porque um
verão depende de tempo que não dá para prever com meses de antecedência. O que ele faz bem é dar faixas honestas:
cerca de 80% dos verões passados caíram dentro da faixa de 80%. O teste está em `data/processed/perspectiva_teste_de_acerto.csv`.

O que governos, escolas, empresas, a distribuidora e cada pessoa podem fazer, com exemplos de outros países e as
fontes, está em [docs/ACTIONS.md](docs/ACTIONS.md) (em inglês, para circular fora do Brasil).

## Como ler e o que não dá para concluir

- **ERA5 não é estação meteorológica.** É uma reanálise: um modelo que junta observações num quadriculado de
  cerca de 30 km. É boa para comparar anos e tendências, mas suaviza temporais localizados e pode diferir
  da estação oficial. Exemplo: na estação do Mirante de Santana, 2026 era o 14º ano mais chuvoso em 83 anos até
  15 de dezembro, segundo a [Climatempo](https://www.climatempo.com.br/noticia/el-nino/chuva-demais-em-sao-paulo-2026-pode-ficar-entre-os-10-anos-anos-mais-chuvosos-em-83-anos); na ERA5 o ano aparece mais alto no ranking. Os totais aqui são da ERA5, não do INMET.
- **"Calor extremo" é relativo a cada cidade.** É um dia com máxima acima da que só 10% dos dias da mesma
  estação passavam em 1961-1990, naquela cidade. Noite abafada segue a mesma regra para a mínima.
  Chuva forte é um dia acima do 1% mais chuvoso de 1961-1990.
- **Correlação não é causa.** A regressão separa tendência e El Niño, mas outros fatores (urbanização,
  Atlântico Sul) também contam. Os intervalos e p-valores estão em `data/processed/efeitos_tendencia_el_nino.csv`.
- **Falta de luz vai de 2018 a outubro de 2026.** São os meses que a ANEEL já publicou; os temporais de dezembro
  de 2026 ainda não entraram. Não dá para descartar que parte do salto de 2023 venha de mudança na forma de registrar,
  mas a contagem bate com o indicador oficial nos anos sem grande temporal.
- **Falta de luz por área:** São os meses que a ANEEL já publicou. A área de cada
  "conjunto elétrico" é definida pela distribuidora e nem sempre coincide com o bairro de mesmo nome.
- **A primavera de 2026 pesa muito.** Sem ela, a relação linear entre ONI e chuva da primavera só passa no
  teste estatístico na capital e em São José dos Campos. A comparação "El Niño forte vs. mediana" (33 de 36)
  já exclui 2026.

## Dados

| Arquivo | O que é |
|---|---|
| `data/raw/oni.ascii.txt` | ONI da NOAA CPC, de 1950 até a estação mais recente |
| `data/raw/era5_*.json` | Máxima, mínima e chuva diárias da ERA5 (via Open-Meteo), uma por cidade, desde 1950 |
| `data/processed/estacoes_por_cidade.csv` | Uma linha por cidade, estação e ano, com todos os indicadores |
| `data/processed/efeitos_tendencia_el_nino.csv` | Tendência por década e efeito por +1 °C de ONI, com intervalo de 95% e p-valor |
| `data/processed/medias_por_fase_e_periodo.csv` | Médias por fase (El Niño, La Niña, neutro) em 1951-1988 e 1989-2026 |
| `data/processed/eventos_el_nino.csv` | Cada El Niño pela regra da NOAA, com início, fim e pico |
| `data/processed/primavera_2026_ranking.csv` | Posição da primavera de 2026 em cada cidade |
| `data/processed/summary.json` | Os números citados neste README |

| `data/processed/energia_*.csv` | Falta de luz na Enel SP: por dia, por área e ano, piores dias e faixas de vento |

O dicionário de cada coluna está em [docs/DICIONARIO_DE_DADOS.md](docs/DICIONARIO_DE_DADOS.md), e cada conta é
explicada para leigos em [docs/METODOLOGIA.md](docs/METODOLOGIA.md).

## Contribua

- **Quer sua cidade aqui?** Acrescente uma linha em [`config/cidades.csv`](config/cidades.csv) pelo navegador, ou
  [peça por uma issue](../../issues/new?template=adicionar-cidade.yml). Serve qualquer cidade do Brasil.
- **Achou um erro?** [Erro nos dados](../../issues/new?template=erro-nos-dados.yml).
- **Conhece uma fonte pública útil?** [Nova fonte de dados](../../issues/new?template=nova-fonte.yml).

Detalhes em [CONTRIBUTING.md](CONTRIBUTING.md). Mudanças de método e correções ficam no [CHANGELOG](CHANGELOG.md).

## Rodar

```bash
pip install -r requirements.txt pytest
python scripts/fetch.py           # baixa ONI e ERA5 (alguns minutos)
python scripts/fetch_energia.py   # baixa as interrupções da ANEEL (cerca de 1,2 GB)
python scripts/build.py           # refaz tabelas, summary.json e gráficos
pytest -q
```

## Fontes

- NOAA Climate Prediction Center, [Oceanic Niño Index](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt)
- ANEEL, [Interrupções de energia elétrica nas redes de distribuição](https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao) (dados abertos)
- Hersbach et al. (2020), ERA5 reanalysis, Copernicus Climate Change Service, acessada pela
  [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)

## Licença

Código sob MIT. Os dados seguem as licenças das fontes (NOAA: domínio público; ANEEL: dados abertos do governo
federal; ERA5: licença Copernicus, via Open-Meteo sob CC BY 4.0).
