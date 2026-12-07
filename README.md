# RV4Android — pacote de reprodução do estudo gov.br

Artefato do artigo *RV4Android: An End-to-End Pipeline for Runtime Verification of Cryptographic API Specifications on Contemporary Android Applications* (SBSeg 2026, JEMS 2610). O artigo apresenta um pipeline de verificação em tempo de execução de especificações de APIs criptográficas em aplicações Android e o aplica a 33 apps gov.br. Este pacote recalcula as estatísticas, a Tabela 1 e a Figura 2 do estudo JCA a partir dos eventos já coletados e distribuídos em CSV. A execução integral do pipeline Android, incluindo instrumentação, exploração com APE e nova coleta de logs, está fora do escopo deste pacote.

## Estrutura do README.md

Este README descreve o ambiente, a instalação, o teste mínimo e como verificar cada reivindicação. Em [data/](data/) ficam as entradas e o [dicionário dos dados](data/dataset.md). [src/govdata.py](src/govdata.py) centraliza a extração e a chave de deduplicação. [src/](src/) contém os scripts das três questões de pesquisa, [tests/](tests/) contém as verificações de paridade com os resultados do artigo e [outputs/](outputs/) recebe as saídas regeneráveis.

## Selos considerados

Os selos solicitados para o JEMS 2610 são **Artefatos Disponíveis (SeloD)**, **Artefatos Funcionais (SeloF)**, **Artefatos Sustentáveis (SeloS)** e **Experimentos Reprodutíveis (SeloR)**. A reprodução descrita abaixo cobre a análise dos dados distribuídos. O documento segue o [modelo de README da CTA do SBSeg 2026](https://doc-artefatos.github.io/sbseg2026/subinstrucoes.html).

## Informações básicas

- **Ambiente validado em 7 de dezembro de 2026.** Windows 11 Pro (build 26300), x86-64, Git Bash, AMD Ryzen 7 5700G (8 núcleos, 16 threads) e aproximadamente 15,4 GiB de RAM visível ao sistema. A validação começou em um clone novo, sem ambiente virtual, CSV extraído, saídas ou caches locais de Python, uv e Matplotlib.
- **Ambiente da Rodada 1 da CTA.** O parecer registra uma VM Ubuntu 24.04 (KVM), com 4 vCPU e 12 GB de RAM. Após instalar uv 0.13.13 com pipx, a CTA executou a instalação, as três análises e os testes no commit avaliado. O pytest registrou 8 testes aprovados em 2,97 s.
- **Hardware.** O processamento é local em CPU. O Matplotlib usa o backend não interativo Agg para gravar o PNG, sem exigir GPU ou interface gráfica. Em Linux x86-64, use Bash e os utilitários equivalentes listados abaixo. As medições desta revisão são do Windows.
- **Disco medido.** Aproximadamente 119 MiB no checkout após o teste, incluindo `.git`, `.venv` e arquivos gerados, mais cerca de 94 MiB no cache de uv e 61 MiB na instalação do Python gerenciada pelo uv. O CSV extraído ocupa 12,4 MiB. São somas dos tamanhos lógicos dos arquivos, com possível compartilhamento de arquivos entre cache e ambiente.
- **Estimativa para planejamento.** Reserve 1 GiB de disco livre e 2 GiB de RAM disponível para a execução local das análises e dos testes. Os mínimos de CPU e RAM e o pico de consumo de memória não foram medidos.
- **Tempos medidos.** Uma execução em ambiente limpo levou 10,72 s para `uv sync --locked` (incluindo downloads), 0,22 s para `bash unzip.sh`, 1,12 s para RQ1, 0,53 s para RQ2, 6,13 s para RQ3 e 4,22 s para a suíte completa (2,91 s segundo o pytest). São tempos de parede de uma execução, sujeitos à rede e à máquina.

## Dependências

| Componente | Requisito e versão verificada |
| --- | --- |
| CPython | `>=3.11` declarado em [pyproject.toml](pyproject.toml) e [uv.lock](uv.lock). Validação com CPython 3.13.15 de 64 bits. |
| uv | Gerencia o Python, o ambiente virtual e a instalação travada. Versão usada 0.12.13. |
| Bash e utilitários | Bash 5.3.15, Info-ZIP UnZip 6.00 e GNU coreutils 8.32 no Git Bash. A extração usa `dirname` e `wc`. O atalho `run_rqs.sh` usa também `tee` e `ls`. |
| curl e sh | Usados no exemplo de instalação oficial do uv no Ubuntu. As versões desses utilitários no ambiente da CTA não foram informadas. |
| Git | 2.56.0.windows.4 usado para obter o checkout. |
| Matplotlib | `>=3.8` declarado, 3.11.1 no lockfile. Usado na geração do gráfico. |
| pytest | `>=8.0` declarado no grupo de desenvolvimento, instalado por padrão pelo uv. Versão travada 9.1.1. |

O lockfile fixa também contourpy 1.3.3, cycler 0.12.1, fonttools 4.63.0, iniconfig 2.3.0, kiwisolver 1.5.0, packaging 26.2, Pillow 12.3.0, pluggy 1.6.0, Pygments 2.20.0, pyparsing 3.3.2, python-dateutil 2.9.0.post0 e six 1.17.0. O NumPy é 2.4.6 no Python 3.11 e 2.5.1 a partir do Python 3.12. O pytest usa colorama 0.4.6 no Windows. RQ1 e RQ2 usam a biblioteca padrão. Os dados necessários acompanham o checkout.

## Preocupações com segurança

O pacote lê CSVs locais e grava saídas no próprio checkout. Os 33 apps aparecem sob os identificadores `app1.apk` a `app33.apk`, atribuídos por uma permutação fixa. O [dicionário de dados](data/dataset.md) detalha os campos removidos ou agregados. Os scripts desta reprodução não executam APKs e dispensam Android SDK, emulador, credenciais e privilégios administrativos. Execute em uma cópia dedicada com uma conta comum. `bash unzip.sh` sobrescreve apenas o CSV extraído do arquivo distribuído. O clone e a instalação em cache frio precisam de acesso ao GitHub para o checkout e ao PyPI para os pacotes. Se precisar instalar o CPython, o uv também acessa a distribuição de Python que ele gerencia. Com o ambiente preparado, a análise dos CSVs e os testes são locais.

## Instalação

No Ubuntu 24.04, instale os pré-requisitos do sistema e use o instalador oficial do uv com a versão usada na validação local. O segundo bloco instala o uv na conta do usuário.

```bash
sudo apt-get update
sudo apt-get install -y git bash coreutils unzip curl ca-certificates
```

```bash
curl -fsSLo uv-install.sh https://astral.sh/uv/0.12.13/install.sh &&
  sh uv-install.sh
export PATH="$HOME/.local/bin:$PATH"
uv --version
```

No Windows, instale o [uv](https://docs.astral.sh/uv/getting-started/installation/) para a sua conta e execute os blocos seguintes em Git Bash com `uv` no `PATH`. Use um checkout novo e mantenha o diretório raiz como diretório de trabalho. Selecione o commit ou a tag em avaliação antes de sincronizar as dependências.

```bash
git clone https://github.com/fernandomarquesaluno-svg/sbseg2026-replication-pack.git
cd sbseg2026-replication-pack
```

```bash
export UV_PYTHON=3.13.15
uv sync --locked
bash unzip.sh
```

A sincronização deve terminar com código zero e criar `.venv/`. A extração deve imprimir `errors.csv rows: 79885  (expected 79885)` e criar `data/errors.csv` a partir de `data/errors.csv.zip`.

## Teste mínimo

Após a instalação, execute na raiz:

```bash
uv run pytest -v
```

O teste mínimo passa se o comando terminar com código zero e o resumo do pytest informar `8 passed`. A suíte verifica os totais, a tabela por especificação, o hashing fraco e as estatísticas de tempo. O roteiro de RQ3 abaixo também verifica a geração do PNG.

## Experimentos

Execute cada comando na raiz após a instalação. Os scripts usam os CSVs fornecidos, com as opções padrão e sem ajustes de configuração. Os tempos observados e a estimativa de recursos para os três experimentos constam em [Informações básicas](#informações-básicas).

### Proveniência dos dados

Segundo o parecer da Rodada 1, a coleta original empregou RV4Android para instrumentar 33 apps gov.br e [APE](https://github.com/phtcosta/ape) para explorar os apps instrumentados, com orçamento de 1 hora por app num emulador Android API 30 x86-64. Os eventos de violação nos logs deram origem ao CSV distribuído. O pacote contém os CSVs anonimizados e o código de análise. Os APKs, os logs originais e a configuração exata do pipeline de coleta não estão incluídos. O link para APE identifica o componente de exploração. A revisão não obteve uma referência verificável ao checkout exato do RV4Android nem comandos suficientes para repetir a coleta.

### RQ1 — prevalência de violações e métodos executados

```bash
uv run src/rq1.py
```

**Resultado esperado.** Em `data/errors_per_app.csv` há 33 apps executados. Cruzando esse total com `data/errors.csv`, o script informa 30 apps afetados (90,9%), 424 violações distintas e 79.885 ocorrências brutas. Entre os 33 apps, o mínimo de métodos executados é 176 e a mediana é 4.529. O campo `methods_executed` está congelado no CSV por app. As estatísticas são recalculadas a partir dessa coluna, e os eventos de cobertura necessários para recontar os métodos não integram o pacote.

### RQ2 — violações por especificação e hashing fraco (Tabela 1)

```bash
uv run src/rq2.py
```

**Resultado esperado.** O script lê `data/errors.csv`. Cada linha é uma ocorrência bruta. A chave de uma violação distinta é `(apk, spec, class, method, source, error_type, message)`. O subconjunto de hashing fraco (SHA-1/MD5), definido por `MessageDigestSpec` e `UnsafeAlgorithm`, contém **96 violações distintas em 28 apps**.

| Especificação | Apps afetados | Violações distintas | Ocorrências brutas |
| --- | ---: | ---: | ---: |
| MessageDigestSpec | 28 | 224 | 37.260 |
| KeyStoreSpec | 9 | 53 | 13.566 |
| SSLContextSpec | 17 | 51 | 10.671 |
| TrustManagerFactorySpec | 17 | 34 | 6.972 |
| SecureRandomSpec | 19 | 25 | 5.823 |
| CipherSpec | 6 | 36 | 5.581 |
| MacSpec | 1 | 1 | 12 |
| Total | | 424 | 79.885 |

### RQ3 — tempo até a primeira detecção (Figura 2)

```bash
uv run src/rq3.py &&
uv run pytest -v tests/test_parity.py::test_time_to_first_stats &&
test -s outputs/time_to_first_ecdf.png
```

**Resultado esperado.** O script agrupa as linhas de `data/errors.csv` pela mesma chave e usa o menor `time` de cada violação. O tempo é medido em segundos desde o primeiro erro registrado para cada app. Esse é o marco zero para interpretar a mediana e a proporção em até 1 s. Os CSVs distribuídos não permitem calcular o tempo desde o início da execução. As 424 violações distintas em 30 apps têm **mediana de 1 s**. Até 1 s são 271/424 (63,9%), até 10 min são 407/424 (96,0%) e o máximo é 3.274 s. O script informa `n=424 bugs, 30 apps` e grava `outputs/time_to_first_ecdf.png`, com a ECDF agregada e as curvas por app. O teste direcionado verifica os tempos e o último comando verifica que o PNG existe e tem conteúdo. Na validação, o Pillow leu e verificou um PNG de 1.373 × 839 pixels. O marcador textual `<1s` do gráfico em x=1 usa o limiar inclusivo `time <= 1`. O gráfico também registra a ressalva do log truncado de `app19.apk`. A [ECDF de referência](figures/time_to_first_ecdf.png) foi regenerada a partir dos CSVs com Matplotlib 3.11.1 e está versionada para consulta. Ela não foi comparada visualmente com a Figura 2 do PDF publicado.

### Execução em lote e integração contínua

Para executar as três análises em sequência e gravar também `outputs/rq1.txt` e `outputs/rq2.txt`, use `bash run_rqs.sh`. O [workflow de integração contínua](.github/workflows/validacao.yml) executa a instalação travada, a extração, as três análises e o teste mínimo no Ubuntu 24.04.

## Validação da Rodada 1

No clone limpo do commit avaliado (`0962ae80b1b3`), `uv sync --locked`, `bash unzip.sh`, os três scripts e `uv run pytest -v` terminaram com código zero. Os resultados calculados coincidiram com os valores indicados nas três subseções, incluindo a mediana verificada pela suíte, a geração do ECDF e os oito testes aprovados.

A Rodada 1 mostra um trecho truncado do comando que falhou. O trecho começa em `cd /artefato`, lê o manifesto e os scripts, lista os diretórios e verifica `uv` e `python3`. A parte visível após o `cd` foi checada na raiz local, onde a leitura, as listagens e a descoberta dos executáveis funcionaram. O parecer confirma que o uv estava ausente no início da execução na VM, mas a linha completa, a saída de erro e o código de saída da inspeção não foram exibidos. A causa exata da falha permanece indeterminada.

## Licença e citação

O pacote é distribuído sob a [licença MIT](LICENSE). Ao reutilizá-lo, cite o artigo e informe o commit ou a tag do artefato empregado.

Pedro Henrique Teixeira Costa e Rodrigo Bonifacio. *RV4Android: An End-to-End Pipeline for Runtime Verification of Cryptographic API Specifications on Contemporary Android Applications*. Salão de Ferramentas, SBSeg 2026. [Programa oficial](https://programacao.sbseg2026.uff.br/).
