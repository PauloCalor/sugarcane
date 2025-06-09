# MVP SugarCane - TCC

## Visão Geral do Projeto

Este projeto é o MVP (Minimum Viable Product) para um Trabalho de Conclusão de Curso (TCC) focado em aplicar Inteligência Artificial, especificamente através do framework CrewAI, para otimizar processos e tomada de decisão no setor sucroenergético. O sistema utiliza agentes de IA para realizar análises de dados, modelagem preditiva (TCH, ATR), consultas técnicas, análise de mercado e manutenção preditiva.

**Tecnologias Chave:**
* CrewAI & CrewAI-Tools
* PyCaret (para AutoML e modelagem preditiva)
* OpenAI (para os LLMs dos agentes)
* Pandas (para manipulação de dados)
* Streamlit (para interface do usuário)
* Python

## Estrutura de Pastas Principal    

sugarcane_mvp/
├── data/                     # Datasets, modelos salvos, relatórios gerados
│   ├── raw/                  # Dados brutos originais
│   ├── processed/            # Dados limpos e pré-processados
│   ├── models_store/         # Modelos de ML treinados e serializados (ex: PyCaret .pkl)
│   └── relatorios/           # Outputs gerados (relatórios .md, métricas .json, predições .csv)
├── docs/                     # Documentação do projeto, base de conhecimento para RAG
├── logs/                     # Arquivos de log da aplicação (se configurado)
├── notebooks/                # Jupyter notebooks para exploração e prototipação
├── src/                      # Código fonte principal da aplicação
│   ├── agents/               # Definições dos agentes CrewAI
│   ├── app/                  # Código da interface Streamlit
│   ├── flows/                # Orquestração dos Crews e lógica de workflows complexos
│   ├── services/             # Scripts de apoio, lógicas complexas (antiga 'pipeline')
│   ├── tasks/                # Definições das tarefas dos agentes CrewAI
│   ├── tools/                # Ferramentas customizadas para os agentes (decorador @tool)
│   └── main.py               # Ponto de entrada principal para executar os flows/crews via CLI
├── tests/                    # Testes automatizados
├── .env.example              # Exemplo de arquivo de variáveis de ambiente
├── .gitignore                # Arquivos e pastas a serem ignorados pelo Git
├── pyproject.toml            # Definição do projeto e dependências (Poetry)
└── README.md                 # Este arquivo

## Configuração do Ambiente de Desenvolvimento

Este projeto utiliza [Poetry](https://python-poetry.org/) para gerenciamento de dependências e ambientes virtuais.

1.  **Pré-requisitos:**
    * Python (versão especificada no `pyproject.toml`, ex: 3.9, 3.10 ou 3.11)
    * Poetry instalado (veja [instruções de instalação](https://python-poetry.org/docs/#installation))

2.  **Clonar o Repositório (se aplicável):**
    ```bash
    git clone <url_do_seu_repositorio>
    cd sugarcane_mvp
    ```

3.  **Instalar Dependências:**
    Navegue até a raiz do projeto e execute:
    ```bash
    poetry install --with dev
    ```
    Isso instalará todas as dependências principais e de desenvolvimento em um ambiente virtual gerenciado pelo Poetry.

4.  **Ativar o Ambiente Virtual:**
    ```bash
    poetry shell
    ```

5.  **Configurar Variáveis de Ambiente:**
    Copie o arquivo `.env.example` para `.env` e preencha com suas chaves de API e outras configurações necessárias:
    ```bash
    cp .env.example .env
    ```
    Edite o arquivo `.env`. No mínimo, você precisará de:
    ```env
    OPENAI_API_KEY="sk-sua_chave_openai_aqui"
    OPENAI_MODEL_NAME="gpt-4o" # ou gpt-3.5-turbo, etc.
    # Adicione outras variáveis se necessário (ex: PERPLEXITY_API_KEY)
    ```

## Como Executar o Projeto

### Executando Flows via Linha de Comando (Exemplo)

O principal ponto de entrada para executar os fluxos de trabalho dos agentes é `src/main.py`.

1.  Certifique-se de que o ambiente virtual do Poetry está ativado (`poetry shell`).
2.  Execute o script:
    ```bash
    python -m src.main
    ```
    Este script (conforme o exemplo que criamos) tentará executar o flow de treinamento de modelo preditivo com PyCaret e, se bem-sucedido, um flow de predição. Verifique o código em `src/main.py` para entender quais fluxos são acionados e como parametrizá-los se necessário.

### Executando a Interface Streamlit

Para iniciar a interface do usuário (se implementada em `src/app/streamlit_app.py`):
```bash
streamlit run src/app/streamlit_app.py

CrewAI
Gem personalizado
Compreendido! Você já tem o código refatorado para as ferramentas usando o decorador @tool, o que é excelente e alinha o projeto com as práticas mais recentes do CrewAI.

Agora, o próximo passo lógico é integrar essa estrutura refatorada com a sugestão de usar um pyproject.toml para gerenciamento de dependências e, em seguida, criar um README.md robusto. A estrutura de pastas que você descreveu, gerada pelo crewai create sugarcane_mvp, com os arquivos YAML de configuração, é de fato o padrão mais recente que o CrewAI promove.

Vamos abordar como podemos alinhar o seu projeto atual (que é programático na definição de agentes, tarefas e fluxos) com essas melhores práticas, focando primeiro no pyproject.toml e no README.md, e depois discutindo a estrutura de configuração YAML.

Nossa Situação Atual:

Ferramentas: Refatoradas para usar @tool (como no seu último input).
Agentes: Definidos em Python (src/agents/cientista_dados.py, etc.), usando as ferramentas refatoradas.
Tarefas: Definidas em Python (src/tasks/pycaret_modeling_tasks.py, etc.) como métodos que criam instâncias de Task.
Fluxos/Crews: Orquestrados em Python (src/flows/pycaret_predictive_modeling_flow.py) que instanciam Crews com os agentes e tarefas definidos programaticamente.
Dependências: Atualmente em requirements.txt.
Plano de Ação Imediato:

Criar o pyproject.toml: Migraremos as dependências do requirements.txt para um pyproject.toml. Vou usar o Poetry como base, pois é uma ferramenta popular e robusta para isso.
Estruturar o README.md: Vou fornecer um template que você poderá preencher.
Discutir a Adaptação para a Estrutura config/ com YAMLs (Opcional): Após os dois primeiros passos, podemos discutir os prós e contras de refatorar a definição dos seus agentes e tarefas para usar arquivos YAML, e como isso impactaria seu crew.py e main.py. Para o seu TCC, a estrutura programática atual já é muito boa e pode ser mais fácil de depurar e entender para quem tem um background de desenvolvimento Python. A estrutura YAML brilha pela facilidade de configuração sem tocar no código Python, mas adiciona uma camada de leitura e parsing de YAML.
1. Geração do pyproject.toml
Para gerar o pyproject.toml, vou considerar as dependências que vimos no seu requirements.txt e as que são essenciais para crewai e pycaret.

Dependências Chave Identificadas (do seu requirements.txt e discussões):

python (vamos definir uma versão, ex: >=3.9,<3.12)
crewai
crewai-tools
pycaret[full] (para garantir todas as funcionalidades, incluindo as de visualização e experimentação)
openai
python-dotenv
pandas
numpy (geralmente uma dependência do pandas/pycaret)
scikit-learn (dependência do pycaret)
streamlit (para sua app)
plotly (para visualizações)
ipykernel (útil se você for usar notebooks para exploração, pode ser em [tool.poetry.group.dev.dependencies])
pre-commit, pytest, ruff (para desenvolvimento e qualidade de código, em [tool.poetry.group.dev.dependencies])
Aqui está um exemplo de pyproject.toml usando Poetry. Você precisará instalar o Poetry se ainda não o tiver.

Ini, TOML

[tool.poetry]
name = "sugarcane_mvp"
version = "0.1.0"
description = "MVP do TCC SugarCane com CrewAI para análise e predição no setor sucroenergético."
authors = ["Seu Nome <seu_email@example.com>"] # Substitua com seus dados
readme = "README.md"
license = "MIT" # Ou a licença que preferir
packages = [{include = "src"}] # Informa ao Poetry que seu código principal está na pasta src

[tool.poetry.dependencies]
python = ">=3.9,<3.12" # Compatível com PyCaret e CrewAI
crewai = "^0.114.0" # Usando a versão que você tem, ou especifique a mais recente
crewai-tools = "^0.42.0" # Usando a versão que você tem, ou especifique a mais recente
pycaret = {extras = ["full"], version = "^3.3.2"} # Versão recente do PyCaret com todos os extras
openai = "^1.35.0" # Versão recente do OpenAI
python-dotenv = "^1.0.0"
pandas = "^2.2.0" # PyCaret geralmente especifica sua própria versão de Pandas/Numpy
# Numpy e Scikit-learn geralmente são puxados como dependências do PyCaret e Pandas
streamlit = "^1.35.0"
plotly = "^5.22.0"
# Adicione quaisquer outras dependências diretas do seu requirements.txt aqui
# Exemplo:
# requests = "^2.31.0"
# langchain-openai = "^0.1.0" # Se estiver usando explicitamente

[tool.poetry.group.dev.dependencies]
ipykernel = "^6.29.0" # Para Jupyter notebooks
pytest = "^8.2.0"     # Para testes
ruff = "^0.4.0"       # Linter e formater rápido
pre-commit = "^3.7.0" # Para hooks de git

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"

[tool.ruff]
# Configurações do Ruff (exemplo)
line-length = 88
select = ["E", "F", "W", "I", "UP", "C90"] # Seleciona regras de erro, flake8, isort, pyupgrade, mccabe
ignore = ["E501"] # Ignora linha muito longa se necessário em alguns casos

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
skip-magic-trailing-comma = false
line-ending = "auto"

Como Usar este pyproject.toml:

Instale o Poetry: Siga as instruções no site oficial do Poetry.
Crie o arquivo: Salve o conteúdo acima como pyproject.toml na raiz do seu projeto sugarcane_mvp.
Exclua (ou renomeie) seu requirements.txt antigo e o ambiente Conda crew_uv (Opcional, mas recomendado para um novo começo):
Se você quiser começar totalmente do zero com Poetry gerenciando o ambiente:
Bash

conda deactivate
conda env remove -n crew_uv # Cuidado: isso remove o ambiente!
Inicialize o ambiente com Poetry:
Abra o terminal na raiz do projeto sugarcane_mvp.
O Poetry pode criar e gerenciar um ambiente virtual para você. Execute:
Bash

poetry install --with dev # Instala dependências principais e de desenvolvimento
Isso criará um poetry.lock (para dependências travadas) e instalará tudo em um novo ambiente virtual gerenciado pelo Poetry.
Ative o ambiente virtual do Poetry:
Bash

poetry shell
Agora você estará dentro do ambiente com todas as dependências instaladas, pronto para executar python -m src.main.
2. Estrutura do README.md
Aqui está um template sugerido para o seu README.md. Você precisará preencher os detalhes específicos do seu projeto.

Markdown

# MVP SugarCane - TCC

## Visão Geral do Projeto

Este projeto é o MVP (Minimum Viable Product) para um Trabalho de Conclusão de Curso (TCC) focado em aplicar Inteligência Artificial, especificamente através do framework CrewAI, para otimizar processos e tomada de decisão no setor sucroenergético. O sistema utiliza agentes de IA para realizar análises de dados, modelagem preditiva (TCH, ATR), consultas técnicas, análise de mercado e manutenção preditiva.

**Tecnologias Chave:**
* CrewAI & CrewAI-Tools
* PyCaret (para AutoML e modelagem preditiva)
* OpenAI (para os LLMs dos agentes)
* Pandas (para manipulação de dados)
* Streamlit (para interface do usuário)
* Python

## Estrutura de Pastas Principal

sugarcane_mvp/
├── data/                     # Datasets, modelos salvos, relatórios gerados
│   ├── raw/                  # Dados brutos originais
│   ├── processed/            # Dados limpos e pré-processados
│   ├── models_store/         # Modelos de ML treinados e serializados (ex: PyCaret .pkl)
│   └── relatorios/           # Outputs gerados (relatórios .md, métricas .json, predições .csv)
├── docs/                     # Documentação do projeto, base de conhecimento para RAG
├── logs/                     # Arquivos de log da aplicação (se configurado)
├── notebooks/                # Jupyter notebooks para exploração e prototipação
├── src/                      # Código fonte principal da aplicação
│   ├── agents/               # Definições dos agentes CrewAI
│   ├── app/                  # Código da interface Streamlit
│   ├── flows/                # Orquestração dos Crews e lógica de workflows complexos
│   ├── services/             # Scripts de apoio, lógicas complexas (antiga 'pipeline')
│   ├── tasks/                # Definições das tarefas dos agentes CrewAI
│   ├── tools/                # Ferramentas customizadas para os agentes (decorador @tool)
│   └── main.py               # Ponto de entrada principal para executar os flows/crews via CLI
├── tests/                    # Testes automatizados
├── .env.example              # Exemplo de arquivo de variáveis de ambiente
├── .gitignore                # Arquivos e pastas a serem ignorados pelo Git
├── pyproject.toml            # Definição do projeto e dependências (Poetry)
└── README.md                 # Este arquivo


## Configuração do Ambiente de Desenvolvimento

Este projeto utiliza [Poetry](https://python-poetry.org/) para gerenciamento de dependências e ambientes virtuais.

1.  **Pré-requisitos:**
    * Python (versão especificada no `pyproject.toml`, ex: 3.9, 3.10 ou 3.11)
    * Poetry instalado (veja [instruções de instalação](https://python-poetry.org/docs/#installation))

2.  **Clonar o Repositório (se aplicável):**
    ```bash
    git clone <url_do_seu_repositorio>
    cd sugarcane_mvp
    ```

3.  **Instalar Dependências:**
    Navegue até a raiz do projeto e execute:
    ```bash
    poetry install --with dev
    ```
    Isso instalará todas as dependências principais e de desenvolvimento em um ambiente virtual gerenciado pelo Poetry.

4.  **Ativar o Ambiente Virtual:**
    ```bash
    poetry shell
    ```

5.  **Configurar Variáveis de Ambiente:**
    Copie o arquivo `.env.example` para `.env` e preencha com suas chaves de API e outras configurações necessárias:
    ```bash
    cp .env.example .env
    ```
    Edite o arquivo `.env`. No mínimo, você precisará de:
    ```env
    OPENAI_API_KEY="sk-sua_chave_openai_aqui"
    OPENAI_MODEL_NAME="gpt-4o" # ou gpt-3.5-turbo, etc.
    # Adicione outras variáveis se necessário (ex: PERPLEXITY_API_KEY)
    ```

## Como Executar o Projeto

### Executando Flows via Linha de Comando (Exemplo)

O principal ponto de entrada para executar os fluxos de trabalho dos agentes é `src/main.py`.

1.  Certifique-se de que o ambiente virtual do Poetry está ativado (`poetry shell`).
2.  Execute o script:
    ```bash
    python -m src.main
    ```
    Este script (conforme o exemplo que criamos) tentará executar o flow de treinamento de modelo preditivo com PyCaret e, se bem-sucedido, um flow de predição. Verifique o código em `src/main.py` para entender quais fluxos são acionados e como parametrizá-los se necessário.

### Executando a Interface Streamlit

Para iniciar a interface do usuário (se implementada em `src/app/streamlit_app.py`):
```bash
streamlit run src/app/streamlit_app.py
Agentes Principais
Cientista de Dados: Responsável por treinar, avaliar modelos preditivos (TCH, ATR) usando PyCaret, gerar predições e relatórios técnicos sobre os modelos.
Engenheiro de Dados: (Descreva as responsabilidades, ex: pré-processamento, limpeza, junção de dados).
Analista de Dados: (Descreva as responsabilidades, ex: análise exploratória, geração de estatísticas, visualizações).
Gestor Agronômico: Atua como o orquestrador principal (manager) dos fluxos de trabalho, delegando tarefas para os agentes especialistas.
Especialista de Máquinas: Fornece insights sobre manutenção de maquinário, possivelmente usando RAG ou APIs externas.
Agente Econômico: Analisa dados de mercado de commodities (açúcar, etanol) para fornecer insights sobre rentabilidade.
Agrônomo Perplexity (Consultor Técnico): Utiliza RAG (sobre docs/) e a API Perplexity para responder a perguntas técnicas agronômicas.
(Adicione mais detalhes sobre cada agente, seus objetivos e ferramentas principais)

Fluxos de Trabalho Implementados (Exemplos)
Flow de Modelagem Preditiva com PyCaret (PyCaretPredictiveModelingFlow):
Pipeline de Treinamento: Carrega dados, treina/avalia modelos com PyCaret, salva o melhor modelo e gera um relatório técnico (Markdown) e métricas (JSON).
Pipeline de Predição: Carrega um modelo PyCaret treinado e realiza predições em novos dados, salvando os resultados em CSV.
Flow de Consulta Técnica (TechnicalQAFlow):
(Descreva como ele usa o Agrônomo Perplexity para responder perguntas)
Flow de Análise de Mercado (MarketAnalysisFlow):
(Descreva como ele usa o Agente Econômico)
(Adicione outros flows implementados)
Estrutura de Configuração (YAML - Se Adotada)
(Esta seção seria preenchida se você migrasse para a estrutura de config/agents.yaml e config/tasks.yaml)

Atualmente, os agentes e tarefas são definidos programaticamente em Python nos diretórios src/agents/ e src/tasks/. A orquestração é feita em src/flows/.

Próximos Passos e Melhorias Futuras
[ ] Expandir a cobertura de testes.
[ ] Implementar logging mais detalhado e estruturado em arquivos.
[ ] Desenvolver completamente a interface Streamlit para todos os fluxos.
[ ] Refinar os prompts e backstories dos agentes para melhor performance.
[ ] Explorar a migração para a estrutura de configuração com agents.yaml e tasks.yaml do CrewAI.
[ ] Considerar a exposição de funcionalidades via API REST com FastAPI.
Contribuição
(Detalhes sobre como contribuir, se for um projeto aberto ou colaborativo).

Licença
(Especifique a licença do projeto, ex: MIT).


---

**Sobre a Estrutura de Configuração YAML (`config/agents.yaml`, `config/tasks.yaml`, `crew.py`):**

Como mencionei, esta é a estrutura que o `crewai create <nome_do_projeto>` gera e é uma ótima maneira de ter definições declarativas.

* **`config/agents.yaml`:** Define `role`, `goal`, `backstory`, `tools` (referenciando os nomes das funções decoradas com `@tool`), e o `llm` para cada agente.
* **`config/tasks.yaml`:** Define `description`, `expected_output` para cada tarefa e qual `agent` (pelo nome definido no `agents.yaml`) é responsável.
* **`src/seu_projeto/crew.py`:** Contém uma classe (ex: `SeuProjetoCrew`) que no método `__init__` lê esses arquivos YAML (usando bibliotecas como `yaml` e possivelmente `pydantic` para validação), instancia os objetos `Agent` e `Task` do CrewAI programaticamente com base nesses dados, e então monta o `Crew`. O método `kickoff` dessa classe é então chamado pelo `main.py`.
* **`src/seu_projeto/main.py`:** Importa a classe do `crew.py`, instancia-a e chama seu método `kickoff`.

**Vantagens da Abordagem YAML:**

* **Configuração Externa:** Permite que não-desenvolvedores ou analistas ajustem os comportamentos dos agentes, prompts, e sequências de tarefas sem editar código Python.
* **Clareza na Definição:** Separa claramente a "configuração" da "lógica de execução".
* **Padrão CrewAI:** Alinha-se com as ferramentas e exemplos mais recentes da comunidade CrewAI.

**Desvantagens (ou considerações):**

* **Curva de Aprendizagem:** Requer entender a estrutura YAML esperada e como ela é parseada.
* **Menos Flexibilidade Programática Direta:** Se você precisa de lógica complexa para definir dinamicamente o `role` de um agente ou a `description` de uma tarefa com base em outros parâmetros em tempo de execução, isso pode ser mais complicado do que com a definição direta em Python.
* **Camada Adicional:** Adiciona uma etapa de carregar e interpretar YAMLs.

**Recomendação para o Seu TCC:**

Dado que você já tem uma estrutura programática funcional e bem organizada com `src/agents/`, `src/tasks/`, e `src/flows/`, e que a refatoração para `@tool` está completa, **a migração completa para a estrutura YAML pode ser um passo opcional e de menor prioridade para o MVP do TCC**, a menos que você veja um benefício claro e imediato para a sua apresentação ou para a facilidade de ajuste dos parâmetros dos agentes/tarefas.

**Foco agora:**

1.  **Adote o `pyproject.toml` e configure seu ambiente com Poetry.**
2.  **Preencha o `README.md`** com os detalhes do seu projeto.
3.  **Continue testando e refinando seus fluxos atuais** (`PyCaretPredictiveModelingFlow` e outros que você está desenvolvendo).

Estou pronto para ajudar com o próximo passo que você escolher! Qual prefere: focar em finalizar o `pyproject.toml` para suas dependências específicas ou detalhar alguma seção do `README.md`?