# 02 Etapas

Versão 2, de 2026-11-29, que segue o plano aprovado (`docs/plano_aprovado_2026-11-29.md`).

As etapas são feitas na ordem, uma de cada vez, e o Luiz revisa cada uma antes da seguinte. Cada etapa fecha com:
- um commit;
- um `docs/NN_etapa.md` com data, versões, máquina, decisões, falhas e soluções;
- uma entrada em `docs/03_decisoes.md`;
- as fontes novas em `docs/referencias.md`.

Os experimentos, bons e ruins, ficam em `docs/experimentos/`.

**Caminho crítico para a coleta:** etapas 2, 3, 4, 5, 6, 7, 9 e 10.

## Etapa 0. Fundação
- [x] Visão, requisitos v1, plano, decisões, nota sobre ausência no OpenAlex, `.env.example` e dicionário dos programas (rascunho).

## Etapa 1. Requisitos e modelagem
- [x] 1.1 Requisitos v2 nas duas visões (`docs/01_requisitos.md`).
- [x] 1.2 Diagramas: casos de uso, domínio, banco, atividade, sequência, implantação, estudo do modelo, ponte com a OpenAlex e questionário (`docs/04_modelagem.md`).
- [x] 1.3 Método das duas frentes de verificação e algoritmo da literatura relacionada (`docs/05_verificacao.md`).
- [x] 1.4 Lista de referências com a situação de cada uma (`docs/referencias.md`).

## Etapa 2. Infraestrutura mínima
- [x] Docker Engine 29.10.1 e Compose v5.8.1 instalados no WSL (2026-11-29).
- [ ] NVIDIA Container Toolkit e teste de GPU num container (precisa de sudo, comandos em `docs/06_infra_gpu.md`).
- [ ] Compose com PostgreSQL, API (FastAPI), web (Vue 3 com FUSE UI pela CLI) e worker com perfil GPU.
- [ ] Migrações dos esquemas `work` e `pub`, fila de jobs, login do administrador no caminho oculto e comando que cria o primeiro usuário.
- [ ] CI com lint, testes e build.

## Etapa 3. Programas, extração e carga (RF-A02 a A04, A14)
- [ ] Coletor das páginas da UFN e do TEDE: dicionário dos 5 programas e lista de áreas de formação do edital do PPGNano.
- [ ] Porte do pipeline do `astas-minimal`, com coleta completa e incremental.
- [ ] Conferência dos totais: 1085 obras no geral e 244 no PPGNano.

## Etapa 4. Corpus (RF-A05)
- [ ] Comparar pymupdf4llm e Docling num subconjunto.
- [ ] Extrair introdução, conclusão e corpo.
- [ ] Traduzir o inglês que falta.
- [ ] Gerar os embeddings em cache.

## Etapa 5. Modelo definitivo (RF-A06, A11)
- [ ] Reproduzir o NMF K=10 do Artigo 2.
- [ ] Testar os candidatos: BERTopic k-means, vetores combinados e variante hierárquica.
- [ ] Aplicar a regra v2, as checagens independentes e congelar o modelo.

## Etapa 6. Rótulos e facetas (RF-A07)

## Etapa 7. OpenAlex e tendências (RF-A08, A10)

## Etapa 8. Literatura relacionada (RF-A09)

## Etapa 9. Relatórios e publicação (RF-A12, A15)

## Etapa 10. Dashboard pública (RF-D01 a D11)

## Etapa 11. Questionário v2
- [ ] Formulário.
- [ ] Painel de análise qualitativa no admin (RF-A16), com gráficos e texto manual ou por LLM local.
- [ ] Piloto com o Luiz e o orientador; versão final do questionário depois do piloto e do parecer do CEP.
- [ ] Texto de emenda ao CEP, se a mudança for substancial.

## Etapa 12. Exportação para a VPS e repositório público
- [ ] README com tutorial, CONTRIBUTING e licença.
