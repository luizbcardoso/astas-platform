# 02 Etapas

Execute na ordem. Cada etapa termina com um commit e com a revisão do Luiz antes da próxima. Marque com [x] ao concluir.

## Etapa 0. Fundação

- [x] 0.1 Visão, requisitos, plano e registro de decisões (`docs/00` a `docs/03`).
- [x] 0.2 Nota sobre a ausência de registros no OpenAlex para o artigo final (`docs/notas/openalex_ausencia.md`).
- [x] 0.3 `.env.example`, `.gitignore` e rascunho do dicionário dos programas (`config/programs.yaml`).

## Etapa 1. Modelagem de software

- [ ] 1.1 Diagrama de casos de uso (visitante e administrador).
- [ ] 1.2 Modelo de domínio (classes `Program`, `Work`, `Researcher`, `Topic`, `OpenAlexTopic`, `Snapshot`, `Job` e associações).
- [ ] 1.3 Modelo relacional do PostgreSQL (tabelas, chaves e índices), separando dados de trabalho e versão publicada.
- [ ] 1.4 Diagramas de sequência: rodar uma etapa pelo painel e abrir `/{sigla}`.
- [ ] 1.5 Diagrama de implantação (containers, portas, GPU, túnel).

## Etapa 2. Pesquisa dos programas

- [ ] 2.1 Coletor das páginas da UFN e do TEDE: nome oficial, sigla, descrição, data de criação, níveis (mestrado, doutorado) e site.
- [ ] 2.2 Dicionário final dos cinco programas, com fonte e data de cada informação, e as variações de nome por coleção.
- [ ] 2.3 Registros com nome de programa que não bate com a coleção (ex.: um registro da coleção 450 com o nome "Ciências da Saúde e da Vida") listados para revisão.

## Etapa 3. Infraestrutura

- [ ] 3.1 Estrutura do repositório (`api/`, `web/`, `worker/`, `deploy/`), Docker Compose com PostgreSQL, API, web e worker.
- [ ] 3.2 Migrações do banco a partir do modelo da etapa 1.
- [ ] 3.3 Login do administrador, caminho oculto e comando de criação do primeiro usuário.
- [ ] 3.4 Frontend Vue 3 com FUSE UI instalado pela CLI oficial, i18n PT/EN e tema claro e escuro.
- [ ] 3.5 CI no GitHub Actions (lint, testes e build das imagens).

## Etapa 4. Coleta e carga no worker

- [ ] 4.1 Portar coleta, limpeza, deduplicação e carga do `astas-minimal` para o PostgreSQL, com os mesmos testes.
- [ ] 4.2 Fila de etapas no próprio PostgreSQL, com estado, log e métricas visíveis no painel.
- [ ] 4.3 Conferir que os totais batem com o `astas-minimal` (1085 trabalhos, 244 do PPGNano).

## Etapa 5. Estudo dos tópicos

- [ ] 5.1 Reproduzir o NMF K=10 do PPGNano e conferir com o Artigo 2 (mesmos tópicos e atribuições).
- [ ] 5.2 Levantamento dos métodos atuais (BERTopic, TopicGPT e variantes, hierarquias por LLM, alinhamento com o OpenAlex) com fontes.
- [ ] 5.3 Rodar os candidatos nos cinco programas com as métricas do Artigo 2, e escolher K por programa.
- [ ] 5.4 Rótulos e subtópicos por LLM com evidência (Qwen3 14B local, Gemini Flash como alternativa).
- [ ] 5.5 Relatório da comparação e decisão do modelo principal (`docs/`).

## Etapa 6. OpenAlex

- [ ] 6.1 Classificador do OpenAlex na GPU, com a API como alternativa.
- [ ] 6.2 Contagens mundiais por ano e ligação entre os tópicos locais e os do OpenAlex.
- [ ] 6.3 Análise dos períodos sem registros relevantes (nota para o artigo).

## Etapa 7. Publicação

- [ ] 7.1 Geração da versão publicada por programa, com manifesto de reprodutibilidade.
- [ ] 7.2 API pública somente leitura sobre a versão publicada, com 404 para sigla desconhecida.

## Etapa 8. Dashboard pública

- [ ] 8.1 Visão geral, tópicos, página do tópico, tópicos × trabalhos e local × global.
- [ ] 8.2 Busca, página do trabalho, página do(a) pesquisador(a) e Sobre.
- [ ] 8.3 Capturas em 360, 768 e 1280 px, nos dois temas e nos dois idiomas, comparando celular e computador.

## Etapa 9. Painel administrativo

- [ ] 9.1 Fonte do TEDE, programas, processamento, revisão, publicação e IA (RF22 a RF27).

## Etapa 10. Testes e implantação

- [ ] 10.1 Teste de carga (160 acessos) e teste em celular real.
- [ ] 10.2 Implantação na VPS substituindo o `astas-interface` em astas.overclk.tech, com o questionário apontando para `/ppgnano`.

## Etapa 11. Repositório público

- [ ] 11.1 README com tutorial completo, CONTRIBUTING, modelos de issue e de pull request, e licença (escolha do Luiz).
