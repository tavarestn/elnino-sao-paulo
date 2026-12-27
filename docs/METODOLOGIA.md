# Como este projeto funciona, explicado do zero

Este guia é para quem não é da área. Cada conta do projeto está aqui em palavras simples, com o
arquivo onde ela é feita, para que qualquer pessoa possa conferir ou refazer.

## 1. O que é o El Niño e como ele é medido

O El Niño é o aquecimento fora do normal da superfície do Oceano Pacífico, perto da linha do Equador.
Ele muda os ventos e a umidade em boa parte do planeta, inclusive no Brasil.

A medida oficial é o **ONI** (Índice Oceânico Niño), publicado pela NOAA, a agência de clima dos EUA.
É a temperatura média do mar numa faixa do Pacífico, em 3 meses seguidos, menos o normal daquela época.

- ONI de **+0,5 °C ou mais**: El Niño
- ONI de **-0,5 °C ou menos**: La Niña (o contrário, o Pacífico mais frio)
- No meio: neutro
- A NOAA só chama de "evento" quando o ONI fica acima de +0,5 °C por pelo menos 5 trimestres seguidos.

Arquivo: `data/raw/oni.ascii.txt`, baixado de [cpc.ncep.noaa.gov](https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt).
Código: `src/elnino/data.py` (`oni`, `phase`) e `src/elnino/analysis.py` (`el_nino_events`).

## 2. De onde vem o clima de cada cidade

O INMET tem estações oficiais, mas nem todas têm séries longas e sem falhas desde 1950. Por isso o projeto usa a
**ERA5**, uma *reanálise* do programa europeu Copernicus.

Reanálise é um modelo do tempo que "refaz" o passado, juntando milhões de observações (estações, balões, satélites)
num quadriculado de cerca de 30 km. Ela tem duas vantagens: não tem buracos e é igual para todas as cidades.

Ela também tem limites, e é importante saber quais:

- **Suaviza extremos locais.** Um temporal que cai num bairro some na média de um quadrado de 30 km.
- **Subestima rajadas de vento.** No temporal de 11/10/2024 a ERA5 marca 42 km/h, mas estações registraram bem mais.
- **Não é igual à estação oficial.** Os totais podem diferir dos do INMET. Por isso o projeto compara anos
  entre si, dentro da mesma fonte, e não mistura fontes.

Arquivos: `data/raw/era5_*.json`, baixados da [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api).
Código: `scripts/fetch.py`.

## 3. O que conta como "calor extremo", "noite abafada" e "chuva forte"

Um dia de 33 °C é comum em Ribeirão Preto e raro em São José dos Campos. Para comparar cidades diferentes,
cada uma é medida contra o **próprio passado**: o período de 1961 a 1990.

- **Dia de calor extremo:** a máxima passou da temperatura que só 10% dos dias da mesma estação passavam em 1961-1990.
  Por definição, uma estação daquela época tinha cerca de 10% de dias assim (o teste
  `test_hot_days_are_about_ten_percent_in_the_base_period` confere isso).
- **Noite abafada:** a mesma regra, para a mínima.
- **Dia de chuva forte:** choveu mais do que em 99% dos dias de 1961-1990.
- **Dia com chuva:** pelo menos 1 mm.

Código: `src/elnino/analysis.py` (`seasonal_table`).

## 4. Como separar El Niño de aquecimento

Se os verões estão mais quentes, pode ser por dois motivos ao mesmo tempo: o planeta esquentando aos poucos, e
alguns anos com El Niño. Para separar, o projeto usa uma **regressão linear**, uma conta que acha a melhor reta:

> indicador = a + b × ano + c × ONI

- **b** diz quanto o indicador sobe por ano (o projeto mostra por década), comparando anos com o mesmo ONI.
- **c** diz quanto ele sobe a cada +1 °C de ONI, comparando anos que estão na mesma tendência.

Cada número vem com um **intervalo de 95%** (a faixa onde o valor real provavelmente está) e um **p-valor**
(menor que 0,05 quer dizer que dificilmente o efeito é só acaso).

O projeto também faz uma conta mais simples, que não depende de reta nenhuma: em quantas primaveras com
El Niño forte choveu acima da mediana da cidade. Quando as duas contas concordam, o resultado é mais confiável.

Código: `src/elnino/analysis.py` (`effects`, `strong_vs_normal`, `eras`).
Resultados: `data/processed/efeitos_tendencia_el_nino.csv`.

## 5. Falta de luz: como medir

A ANEEL obriga cada distribuidora a informar **toda interrupção de energia**: quando começou, quando voltou,
quantos clientes ficaram sem luz, em qual área (o "conjunto elétrico") e a causa (vento, árvore, falha de
equipamento etc.). O projeto usa os registros da Enel SP, que aparece nos dados com o nome antigo, Eletropaulo.

A medida principal é **clientes-hora sem luz**: 1.000 clientes sem luz por 3 horas são 3.000 clientes-hora.
Dividindo pelos clientes de uma área, sai **quantas horas um cliente típico daquela área ficou sem luz no ano**.
É a mesma ideia do DEC, o indicador oficial da ANEEL, com uma diferença importante:

**Expurgos.** As regras da ANEEL permitem tirar do indicador oficial as interrupções em "dias críticos" e em
situações de emergência, que são justamente os grandes temporais. Este projeto conta **tudo**, e mostra à parte
quanto foi expurgado. Assim dá para ver as horas que o cliente realmente passou sem luz, e não só as que entram na meta.

Cuidados:

- Só entram interrupções **não programadas** (as avisadas com antecedência ficam de fora).
- A ANEEL mudou o formato do arquivo em janeiro de 2026. O código traduz os dois formatos para as mesmas colunas. Até 2022, o campo de causa separava as partes com " - ", depois com ";"; o código lê os dois. Os registros vão de 2018 em diante (o arquivo de 2017 não traz a Enel SP).
- Os arquivos de 2025 vinham com linhas repetidas; o código remove duplicatas.
- O ano corrente só está completo até o último mês publicado pela ANEEL.

**A prova de que a conta é a mesma da ANEEL.** A ANEEL publica também o DEC oficial de cada área, mês a mês. Em 2020 e
2021, anos sem grande temporal, a soma de todas as interrupções deu 7,3 e 6,4 horas por cliente, e o DEC oficial
7,5 e 6,8. Como os dois quase coincidem quando há pouco expurgo, a diferença dos anos seguintes mostra o tamanho
dos expurgos, e não um erro de conta. Um teste (`test_full_count_matches_official_indicator_before_the_big_storms`)
confere isso sempre que os dados mudam.

Código: `scripts/fetch_energia.py` e `src/elnino/energia.py`.

## 6. Como conferir qualquer número

1. Todo número do README está em `data/processed/summary.json`.
2. Cada tabela de `data/processed` tem as colunas explicadas em [DICIONARIO_DE_DADOS.md](DICIONARIO_DE_DADOS.md).
3. Para refazer tudo do zero no seu computador: `pip install -r requirements.txt`, depois `python scripts/fetch.py`,
   `python scripts/fetch_energia.py` e `python scripts/build.py`.
4. Os testes (`pytest`) conferem as definições e os principais resultados a cada mudança. Se um resultado do
   README deixar de valer com dados novos, um teste falha e avisa.

Achou um erro? Abra uma issue com o modelo "Erro nos dados". Erros encontrados e corrigidos ficam registrados no
[CHANGELOG](../CHANGELOG.md).

## 7. O painel dos próximos 7 dias e a estimativa do verão

A página em inglês tem duas partes que olham para a frente:

- **Próximos 7 dias:** o navegador de quem abre a página pede a previsão à Open-Meteo e aplica as mesmas réguas de
  "calor extremo" e "noite abafada" de cada cidade (estão em `data/processed/limites_calor_por_cidade.csv`). O vento
  é marcado a partir de 50 km/h e de 60 km/h, as faixas em que as horas sem luz mais subiram no passado. A previsão
  vem de outro modelo, então o vento é só um aviso aproximado.
- **Estimativa do verão:** a mesma regressão do item 4, calculada para o próximo verão em vários cenários de El Niño,
  com uma faixa de 80%. Antes de mostrar, o projeto testou a conta em cada verão passado sem deixar o modelo ver o
  ano testado: ela erra só um pouco menos que a média dos 30 anos anteriores, e cerca de 80% dos verões caíram dentro
  da faixa. Por isso deve ser lida como mudança de chances, não como previsão certa. O teste está em
  `data/processed/perspectiva_teste_de_acerto.csv`.
