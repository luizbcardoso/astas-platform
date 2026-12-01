# 07 Fluxo completo (checklist)

Do zero até a dissertação, na ordem. Cada fase só começa quando o **portão** da anterior está cumprido. O detalhe de cada item está no backlog (`06_backlog.md`, pelo ID) e nas decisões (`decisoes.md`).

Legenda: [x] feito · [ ] a fazer · (L) depende do Luiz.

## Passo 0. Planejamento

- [x] Requisitos, arquitetura, método, interface, ambiente e decisões (`01` a `05`, `decisoes.md`)
- [x] Referências conferidas (`referencias.md`)
- [x] Docling na GPU testado no Docker (`guias/docling_docker.md`)
- [x] Extração dos PDFs testada nos 244 trabalhos, com a regra das versões (`guias/extracao_pdf/`)
- [x] Questionário em rascunho e livro de códigos (`questionario.md`, `config/questionario.yaml`)
- [x] ODS: modelo, nomes, cores e validação definidos (`notas/ods.md`, `config/sdgs.yaml`)

**Portão:** plano aprovado pelo Luiz. (L)

## Passo 1. Infraestrutura (E2)

- [ ] Estrutura de pastas, Compose com `db`, `api`, `web` e `worker` (perfis `gpu` e `cpu`), `.env` validado
- [ ] Migrações dos esquemas `work` e `pub`, log comum e fila de jobs
- [ ] Admin: conta na primeira visita, login com sessão no banco, troca de senha (D55)
- [ ] O agente instala o FUSE e escolhe os componentes (D68); tema, i18n PT/EN, layout
- [ ] Capturas automáticas (360, 768, 1280 e 240 px; claro e escuro; PT e EN), diagramas e CI
- [ ] Protótipo navegável com os dados do Artigo 2 (E2-13), revisado no celular e no computador (L)

**Portão:** tudo sobe com `docker compose up`; o protótipo foi aprovado.

## Passo 2. Dados (E3)

- [ ] Programas e áreas do edital conferidos na fonte (E3-02)
- [ ] Coleta completa, depois incremental sem novidades (1116 registros)
- [ ] **Limpar de novo:** regras com auditoria, pesquisadores, deduplicação, ano pela capa
- [ ] PDFs conferidos pelo MD5: falta, baixa; diferente, sobrescreve; igual, mantém (D58)
- [ ] Telas do admin: Programas, Coleta, Limpeza e revisão (`04_interface.md`, seção Admin)

**Portão:** 1085 trabalhos, 244 no PPGNano, ou a diferença explicada.

## Passo 3. Corpus (E4)

- [ ] Versão final de cada trabalho antes de extrair (D71); `versoes.md` reproduzido
- [ ] Extração em camadas e seções pelo sumário (D70), com testes por grupo do catálogo
- [ ] Amostra de 30 conferida a olho (L)
- [ ] Tokens por seção com o tokenizador do Qwen3
- [ ] Tradução do que falta em inglês, marcada como IA; embeddings no pgvector

**Portão:** introdução e conclusão em pelo menos 242 de 244.

## Passo 4. Modelo (E5)

- [ ] NMF K=10 do Artigo 2 reproduzido (linha de base)
- [ ] Métricas com testes; grade de candidatos
- [ ] LLM: configurações C1 a C3 e estratégias de contexto S1 a S5 na amostra de calibração (D53)
- [ ] Perfil por LLM (entrada C) e comparação das entradas A, B e C
- [ ] Regra de escolha e modelo padrão, configurável no admin

**Portão:** modelo padrão escolhido só por critérios internos, com os números registrados.

## Passo 5. Rótulos e facetas (E6)

- [ ] Rótulos PT/EN revisados e editáveis (L)
- [ ] Reatribuição pelos rótulos e facetas com evidência; amostra conferida

## Passo 6. OpenAlex e ODS (E7)

- [ ] Taxonomia carregada; classificador local em 8 bits, com a API como alternativa
- [ ] Cruzamento nos 4 níveis, séries do mundo e do Brasil, tendência e ausência
- [ ] ODS: conferência dos scores publicados; 3 execuções com média; consistência, cobertura e diversidade; 30 trabalhos julgados por LLM (E7-07 a E7-09)

## Passo 7. Literatura relacionada (E8)

- [ ] Candidatos em cache, pontuação com o motivo, precisão@10 contra as linhas de base

## Passo 8. Relatório, dashboard e publicação (E9, E10)

- [ ] Relatório do PPGNano exportável
- [ ] Dashboard: Início, Tópicos, Trabalhos, Mundo, Trabalho, Como foi feito; ODS em etiquetas; convites ao questionário sem interromper
- [ ] Carga: p95 abaixo de 1 s com 160 acessos
- [ ] Publicar, despublicar, voltar e congelar

**Portão:** a dashboard publicada passa nas capturas e na carga. O servidor público fica fora do escopo: o Luiz configura (D73).

## Passo 9. Questionário: página e teste (E11-01 a E11-04)

- [ ] Formulário montado no Google Forms a partir de `questionario.md`, ainda bloqueado (L)
- [ ] Página do questionário no admin: CSV → gráficos → relatório → PDF pela impressão
- [ ] O Luiz e o orientador respondem; o agente junta respostas aleatórias num arquivo temporário fora do repositório, gera o PDF e apaga o arquivo (D60, D74) (L)
- [ ] Ajustes das perguntas (só no `questionario.md` e no `config/questionario.yaml`) e da página

**Portão:** o Luiz e o orientador aprovam o formulário e o relatório. (L)

## Passo 10. Coleta (depois do parecer do CEP)

- [ ] Parecer aprovado (L)
- [ ] Versão congelada; T01…Tn no formulário; TCLE aprovado na seção 0; link colado no admin (E11-05)
- [ ] Link enviado aos participantes (L)
- [ ] Ao fim: desligar "Aceitando respostas" e baixar o CSV

## Passo 11. Análise e escrita

- [ ] CSV real lido na página; conferência à mão numa amostra (E11-06)
- [ ] Relatório em PDF; análise de conteúdo dos comentários, à mão
- [ ] Resultados nos documentos de etapa e na dissertação (L)

## Passo 12. Repositório público (E12)

- [ ] README com tutorial do zero, seguido numa pasta limpa
- [ ] CONTRIBUTING e licença MIT

## Fora do código, em paralelo

- [ ] Logo do ASTAS pelo designer, trocando os arquivos com os mesmos nomes (L)
- [ ] Parecer do CEP (L)
