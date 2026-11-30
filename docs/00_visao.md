# 00 Visão do projeto

Data: 2026-11-29. Autor: Luiz Batista Cardoso (PPGNano, UFN).

## O que é

O ASTAS (AI-Driven Scientometrics Trend Analysis System) mostra **o que cada programa de pós-graduação pesquisa** e como esses temas se comparam com a literatura mundial. Ele lê as teses e dissertações do repositório institucional (TEDE da UFN), encontra os tópicos de pesquisa nos resumos e compara cada tópico com o OpenAlex ano a ano.

Este repositório é a versão final da plataforma. Ele reúne as três etapas que antes ficavam separadas:

| Etapa | Repositório de origem | Artigo |
|---|---|---|
| Coleta, limpeza e carga | `astas-minimal` | Artigo 1, pipeline do TEDE para banco estruturado |
| Tópicos e comparação com o OpenAlex | `astas-topicmodel` | Artigo 2, NMF K=10 sobre os resumos em inglês |
| Apresentação | `astas-interface` (Dash, só o PPGNano) | Dissertação, questionário do CEP |

Os repositórios de origem não são alterados. O código deles é a base, adaptado e melhorado aqui (D19): o que muda fica registrado com o motivo.

## Duas partes

1. **Painel administrativo** (`/admin`, com login). O administrador configura a fonte do TEDE, escolhe os programas, roda as etapas de processamento e publica uma versão dos dados. Todo cálculo pesado (modelos de tópicos, classificador do OpenAlex, LLM) acontece aqui, fora do ar.
2. **Dashboard pública** (`/dashboard/{sigla}`, por exemplo `/dashboard/ppgnano`). Ela não tem login e lê apenas a versão publicada. Ninguém executa modelo enquanto a página está aberta. Se a sigla não existe ou o programa não foi publicado, a resposta é 404.

## Foco

O centro da dashboard são os **tópicos e a relação deles com os trabalhos**: quais temas existem, quantos trabalhos cada um tem, como mudam no tempo e onde ficam no mapa mundial do OpenAlex. Pessoas (orientadores, coorientadores e autores) aparecem como contexto, não como tema principal.

## Escopo

- Os cinco programas da UFN que aparecem no TEDE ficam num dicionário fixo (`config/programs.yaml`). Não há tela para cadastrar outros programas.
- O PPGNano é o estudo de caso validado nos artigos e no questionário. Os outros quatro usam o mesmo procedimento.
- A dashboard pública não registra quem acessa: não usa cookies, contagem de acessos nem log de acesso.

## Atores

| Ator | O que faz |
|---|---|
| Visitante | Abre `/dashboard/{sigla}`, explora tópicos e trabalhos e busca por palavra. Inclui os participantes do questionário. |
| Administrador | Entra em `/admin`, configura, processa, revisa e publica. |
| TEDE (sistema externo) | Fornece os registros por OAI-PMH. |
| OpenAlex (sistema externo) | Fornece a classificação de tópicos (por API ou pelo classificador local) e as contagens mundiais por ano. |
| Provedor de LLM (sistema externo) | Ollama local (padrão) ou Gemini Flash por API. Gera rótulos, traduções e descrições. |

## Glossário

| Termo | Significado |
|---|---|
| Programa (`Program`) | Programa de pós-graduação. Uma coleção do TEDE pode ter tido nomes diferentes ao longo do tempo (ex.: "Mestrado Acadêmico em Nanociências" e depois "Programa de Pós-Graduação em Nanociências"); os nomes viram um único programa. |
| Trabalho (`Work`) | Tese ou dissertação depositada no TEDE. |
| Pesquisador(a) (`Researcher`) | Pessoa que aparece num trabalho como autor(a), orientador(a) ou coorientador(a). A banca fica só como texto nos detalhes do trabalho. |
| Tópico (`Topic`) | Tema encontrado pelo modelo de tópicos nos resumos de um programa. |
| Tópico OpenAlex | Um dos 4.516 tópicos da classificação do OpenAlex, com hierarquia subfield, field e domain. |
| Versão publicada (`Snapshot`) | Conjunto congelado das tabelas de apresentação que a dashboard lê. |
| Etapa (`Job`) | Uma execução de processamento disparada pelo painel (coleta, tópicos, OpenAlex etc.). |
