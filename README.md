# projeto-padroes-comportamentais (MediClinic)

AV3 – Padrões Comportamentais. Grupo: __ | Entrega: __/__/____

## Divisão de responsabilidades

| Padrão | Responsável | Relatório analisa (outro padrão) |
|---|---|---|
| Interpreter | _Nome do aluno_ | _preencher_ |
| _padrão 2_ | _aluno 2_ | |
| _padrão 3_ | _aluno 3_ | |
| _padrão 4_ | _aluno 4_ | |

## Como compilar e executar (Java 17+)

```bash
mkdir -p out
javac -encoding UTF-8 -d out $(find src test -name '*.java')
java -cp out br.edu.clinica.main.ClinicaMain
```

No IntelliJ, basta executar `ClinicaMain` (a pasta `test` deve estar marcada como *Test Sources Root*).

## Interpreter — Interpretação de prescrições

**Problema:** `PrescricaoService.interpretar` apenas imprimia o texto da prescrição (`"1cp 8/8h por 5d"`), sem extrair dose, intervalo e duração.

**Solução:** gramática simples, uma classe por regra, em `src/br/edu/clinica/interpreter/`:

```
prescricao ::= dose intervalo duracao
dose       ::= INTEIRO "cp"
intervalo  ::= INTEIRO "/" INTEIRO "h"
duracao    ::= "por" INTEIRO "d"
```

| Papel GoF | Classe |
|---|---|
| AbstractExpression | `ExpressaoPrescricao` |
| TerminalExpression | `ComprimidosExpression`, `IntervaloExpression`, `DuracaoExpression` |
| NonterminalExpression | `PrescricaoExpression` |
| Context | `ContextoPrescricao` |
| Client | `InterpretadorPrescricao` |

Classes de apoio: `PosologiaInterpretada` (resultado), `PrescricaoInvalidaException`, `Numeros`.
Classes modificadas: `PrescricaoService` (usa o interpretador e retorna a posologia) e `PrescricaoController` (exibe resultados e erros).

**Verificar:**

```bash
java -cp out br.edu.clinica.interpreter.PrescricaoInterpreterTest   # 11 testes
java -cp out br.edu.clinica.main.ClinicaMain                        # seção "Interpreter — Prescrição"
```

Saída esperada na demonstração: `1 comprimido(s) a cada 8h por 5 dia(s) -> 3 dose(s)/dia, 15 comprimido(s) no total`.

<!-- Adicionar abaixo as seções dos outros três padrões do grupo. -->
