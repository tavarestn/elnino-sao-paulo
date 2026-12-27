# Como contribuir

Qualquer pessoa pode ajudar, mesmo sem saber programar.

## Sem programar

- **Pedir uma cidade nova:** abra uma issue com o modelo [Adicionar cidade](../../issues/new?template=adicionar-cidade.yml).
- **Apontar um erro:** use o modelo [Erro nos dados](../../issues/new?template=erro-nos-dados.yml). Diga qual número,
  em qual arquivo ou gráfico, e de onde vem o valor que você acha certo.
- **Sugerir uma fonte de dados:** use o modelo [Nova fonte de dados](../../issues/new?template=nova-fonte.yml).
  Precisa ser dado público, com link e licença.

## Adicionar uma cidade você mesmo (2 minutos, pelo navegador)

1. Abra [`config/cidades.csv`](config/cidades.csv) e clique no lápis para editar.
2. Acrescente uma linha no fim, no mesmo formato:
   ```
   Londrina,Londrina,PR,-23.31,-51.16,seu-usuario-do-github
   ```
   - 1ª coluna: nome sem acento (vira o nome do arquivo)
   - 2ª coluna: nome como deve aparecer nos gráficos
   - latitude e longitude do centro da cidade, com ponto decimal (o Google Maps mostra ao clicar com o botão direito)
3. Clique em "Propose changes" e depois em "Create pull request".

Os testes conferem se a linha está certa. Depois que a mudança entra, a próxima atualização automática baixa o
clima da cidade nova desde 1950 e ela passa a aparecer nas tabelas e gráficos.

## Mudar o código

```bash
git clone https://github.com/tavarestn/elnino-sao-paulo
cd elnino-sao-paulo
pip install -r requirements.txt pytest
python scripts/fetch.py           # clima e El Niño
python scripts/fetch_energia.py   # falta de luz (baixa cerca de 1,2 GB da ANEEL)
python scripts/build.py
pytest -q
```

Regras do projeto:

- **Toda fonte com link.** Nenhum número sem origem pública.
- **Todo número do README vem do código** (`data/processed/summary.json`), nunca digitado à mão sem conferir.
- **Separe fato de interpretação.** Escreva o que os dados mostram e, à parte, o que não dá para concluir.
- **Explique como para um leigo.** Se uma conta nova entra, ela ganha uma seção em [docs/METODOLOGIA.md](docs/METODOLOGIA.md)
  e suas colunas entram em [docs/DICIONARIO_DE_DADOS.md](docs/DICIONARIO_DE_DADOS.md) (um teste cobra isso).
- Escreva testes para o que mudar.

## Código de conduta

Respeito acima de tudo. Discordar de um número é bem-vindo; atacar pessoas, não.
