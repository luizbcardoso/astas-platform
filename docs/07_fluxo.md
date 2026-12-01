# 07 Fluxo completo (checklist)

Do zero até a dissertação, na ordem. Cada fase só começa quando o **portão** da anterior está cumprido. O detalhe de cada item está no backlog (`06_backlog.md`, pelo ID) e nas decisões (`decisoes.md`).

Legenda: [x] feito · [ ] a fazer · (L) depende do Luiz.

## 0. Planejamento

- [x] Requisitos, arquitetura, método, interface, ambiente e decisões (`01` a `05`, `decisoes.md`)
- [x] Referências conferidas (`referencias.md`)
- [x] Docling na GPU testado no Docker (`guias/docling_docker.md`)
- [x] Extração dos PDFs testada nos 244 trabalhos, com a regra das versões (`guias/extracao_pdf/`)
- [x] Questionário em rascunho e livro de códigos (`questionario.md`, `config/questionario.yaml`)
- [x] ODS: modelo, nomes, cores e validação definidos (`notas/ods.md`, `config/sdgs.yaml`)

**Portão:** plano aprovado pelo Luiz. (L)

## 1. Infraestrutura (E2)

- [ ] Estrutura de pastas, Compose com `db`, `api`, `web` e `worker` (perfis `gpu`, `cpu` e `api`), `.env` validado
- [ ] Migrações dos esquemas `work` e `pub`, log comum e fila de jobs
- [ ] Admin: conta na primeira visita, login com sessão no banco, troca de senha (D55)
- [ ] O agente instala o FUSE e escolhe os componentes (D68); tema, i18n PT/EN, layout
- [ ] Capturas automáticas (360, 768, 1280 e 240 px; claro e escuro; PT e EN), diagramas e CI
- [ ] Protótipo navegável com os dados do Artigo 2 (E2-13), revisado no celular e no computador (L)

**Portão:** tudo sobe com `docker compose up`; o protótipo foi aprovado.

## 2. Dados (E3)

- [ ] Programas e áreas do edital conferidos na fonte (E3-02)
- [ ] Coleta completa, depois incremental sem novidades (1116 registros)
- [ ] **Limpar de novo:** regras com auditoria, pesquisadores, deduplicação, ano pela capa
- [ ] PDFs conferidos pelo MD5: falta, baixa; diferente, sobrescreve; igual, mantém (D58)
- [ ] Telas do admin: Programas, Coleta, Limpeza e revisão (`04_interface.md`, seção Admin)

**Portão:** 1085 trabalhos, 244 no PPGNano, ou a diferença explicada.

## 3. Corpus (E4)

- [ ] Versão final de cada trabalho antes de extrair (D71); `versoes.md` reproduzido
- [ ] Extração em camadas e seções pelo sumário (D70), com testes por grupo do catálogo
- [ ] Amostra de 30 conferida a olho (L)
- [ ] Tokens por seção com o tokenizador do Qwen3
- [ ] Tradução do que falta em inglês, marcada como IA; embeddings no pgvector

**Portão:** introdução e conclusão em pelo menos 242 de 244.

## 4. Modelo (E5)

- [ ] NMF K=10 do Artigo 2 reproduzido (linha de base)
- [ ] Métricas com testes; grade de candidatos
- [ ] LLM: configurações C1 a C3 e estratégias de contexto S1 a S5 na amostra de calibração (D53)
- [ ] Perfil por LLM (entrada C) e comparação das entradas A, B e C
- [ ] Regra de escolha e modelo padrão, configurável no admin

**Portão:** modelo padrão escolhido só por critérios internos, com os números registrados.

## 5. Rótulos e facetas (E6)

- [ ] Rótulos PT/EN revisados e editáveis (L)
- [ ] Reatribuição pelos rótulos e facetas com evidência; amostra conferida

## 6. OpenAlex e ODS (E7)

- [ ] Taxonomia carregada; classificador local em 8 bits, com a API como alternativa
- [ ] Cruzamento nos 4 níveis, séries do mundo e do Brasil, tendência e ausência
- [ ] ODS: conferência dos scores publicados; 3 execuções com média; consistência, cobertura e diversidade; 30 trabalhos julgados por LLM (E7-07 a E7-09)

## 7. Literatura relacionada (E8)

- [ ] Candidatos em cache, pontuação com o motivo, precisão@10 contra as linhas de base

## 8. Relatório, dashboard e publicação local (E9, E10)

- [ ] Relatório do PPGNano exportável
- [ ] Dashboard: Início, Tópicos, Trabalhos, Mundo, Trabalho, Como foi feito; ODS em etiquetas; convites ao questionário sem interromper
- [ ] Carga: p95 abaixo de 1 s com 160 acessos
- [ ] Publicar, despublicar, voltar, congelar e exportar (E9-02, E9-03)

**Portão:** a dashboard publicada localmente passa nas capturas e na carga.

## 9. Teste com o orientador (piloto da equipe)

- [ ] Painel do questionário mostrado com dados fictícios, gerados e apagados fora do git (E11-02b, D60) (L)
- [ ] Formulário montado no Google Forms a partir de `questionario.md`, ainda bloqueado (E11-01)
- [ ] Luiz e orientador usam a dashboard e o formulário no celular e no computador (L)
- [ ] O retorno dos dois vai para o Claude; os ajustes são feitos e registrados (E11-03)

**Portão:** Luiz e orientador aprovam a dashboard e o formulário. (L)

## 10. Ir ao ar (antes da coleta)

- [ ] Implantação na VPS em **astas.overclk.tech**, substituindo o `astas-interface` (D08, E9-04)
- [ ] Conferir que não há log de acesso: nem no servidor, nem no túnel ou proxy que estiver na frente, com a retenção do Cloudflare verificada se ele for usado (RNF08)
- [ ] Capturas e carga repetidas no endereço público

## 11. Congelamento (depois do parecer do CEP)

Só acontece com **as duas coisas prontas**: parecer aprovado e portão 10 cumprido. Se o parecer chegar antes, o formulário espera.

- [ ] Parecer do CEP aprovado (L)
- [ ] Versão congelada no admin (`frozen_at`); cópia de segurança do banco dessa versão (`pg_dump`), guardada com o manifesto
- [ ] Rótulos T01…Tn copiados da versão congelada para a pergunta T0 do formulário
- [ ] TCLE na versão aprovada colado na seção 0
- [ ] Link do formulário colado no admin; os convites aparecem na dashboard
- [ ] Resposta de teste: CSV baixado e lido pelo painel; a resposta é apagada no Forms

## 12. Coleta

- [ ] Link enviado aos participantes (L)
- [ ] A versão não muda até o fim; nenhum acompanhamento de quem acessa
- [ ] Ao fim: desligar "Aceitando respostas" e baixar o CSV oficial para a máquina local (D66)

## 13. Análise e escrita

- [ ] CSV real importado no painel local (E11-02c); conferência à mão numa amostra
- [ ] Mediana, intervalo interquartil, concordância, "Não sei" à parte e barras divergentes, por item, tópico e perfil; grupos com menos de 3 respostas omitidos
- [ ] Spearman entre a nota humana e as métricas de cada tópico
- [ ] Análise de conteúdo dos comentários, feita à mão
- [ ] Resultados nos documentos de etapa e na dissertação (L)

## 14. Repositório público (E12)

- [ ] README com tutorial do zero, seguido numa pasta limpa
- [ ] CONTRIBUTING e licença MIT
- [ ] Tutorial de implantação conferido contra a VPS em uso

## Fora do código, em paralelo

- [ ] Logo do ASTAS pelo designer, trocando os arquivos com os mesmos nomes (L)
- [ ] Parecer do CEP (L)
