[README.md](https://github.com/user-attachments/files/35715458/README.md)
# projeto-padroes-comportamentais (MediClinic)

AV3 – Padrões Comportamentais. Grupo: CMID | Entrega: 02/12/2026

**Integrantes:** João Arthur, João Vitor Newton, Paulo Henrique e Renan Pedrosa Sampaio

## Divisão de responsabilidades

| Padrão | Responsável | Relatório analisa (outro padrão) |
|---|---|---|
| Command | João Arthur Cavalcante Torres | Template Method |
| Mediator | Renan Pedrosa Sampaio | Command |
| Interpreter | Paulo Henrique | Mediator |
| Template Method | João Vitor Newton | Interpreter |

## Como compilar e executar

### Padrões em Java (Command, Mediator, Interpreter) — Java 17+

```bash
mkdir -p out
javac -encoding UTF-8 -d out $(find src test -name '*.java')
java -cp out br.edu.clinica.main.ClinicaMain
```

No IntelliJ, basta executar `ClinicaMain` (a pasta `test` deve estar marcada como *Test Sources Root*).

### Template Method (Python 3)

```bash
python template_method.py
```

> O Template Method foi implementado como um exemplo independente em Python e **não faz parte** do código Java do MediClinic.

## Resumo dos padrões

| Padrão | Onde está | Serviço do MediClinic afetado | Como verificar |
|---|---|---|---|
| Command | `src/br/edu/clinica/command/` | `AtendimentoService` | `ComandoConsultaTest` (21 testes) |
| Mediator | `src/br/edu/clinica/mediator/` | `ComunicacaoService` | `ClinicaMediatorTest` (13 testes) |
| Interpreter | `src/br/edu/clinica/interpreter/` | `PrescricaoService` | `PrescricaoInterpreterTest` (11 testes) |
| Template Method | `template_method.py` | — (exemplo independente) | execução do script |

---

## Command — Registrar, remarcar e cancelar consultas

**Problema:** `AtendimentoService.criarConsulta/alterarConsulta/cancelarConsulta` apenas imprimiam uma mensagem. Nada era guardado, não havia validação (duas consultas do mesmo médico no mesmo horário passavam), não era possível desfazer uma operação feita por engano, nem deixar operações em uma fila para executar depois.

**Solução:** cada operação virou um objeto (`Command`) com `execute()` e `undo()`. Um invocador (`InvocadorDeComandos`) executa qualquer comando sem conhecer seus detalhes e mantém o histórico (desfazer/refazer), a fila (FIFO) e o log. Código em `src/br/edu/clinica/command/`.

| Papel GoF | Classe |
|---|---|
| Command | `Command` (interface) |
| ConcreteCommand | `CriarConsultaCommand`, `AlterarConsultaCommand`, `CancelarConsultaCommand` |
| Receiver | `AgendaDeConsultas` |
| Invoker | `InvocadorDeComandos` |
| Client | `AtendimentoService` |

Classes de apoio: `ComandoInvalidoException`.
Classes modificadas: `AtendimentoService` (monta os comandos e delega ao invocador; `criarConsulta`, `alterarConsulta` e `cancelarConsulta` agora retornam `boolean`; `alterarConsulta` recebe a nova data/hora; novos `desfazer`, `refazer`, `enfileirarCriacao`, `enfileirarCancelamento`, `processarFila`) e `AtendimentoController` (método `registrarConsulta` demonstra desfazer, conflito de horário e fila). O modelo (`Consulta`, `Medico`, `Paciente`) não foi alterado.

Regras: consulta não entra duas vezes na agenda; mesmo médico não pode ter duas consultas ativas no mesmo horário; só se remarca consulta `AGENDADA`; não se cancela consulta já `CANCELADA` ou `CONCLUIDA`; comando rejeitado não altera nada e não entra no histórico de desfazer; uma nova execução invalida o "refazer"; na fila, um comando rejeitado não interrompe os seguintes.

**Verificar:**

```bash
java -cp out br.edu.clinica.command.ComandoConsultaTest   # 21 testes
java -cp out br.edu.clinica.main.ClinicaMain                # seção "Command — Registrar/Alterar/Cancelar"
```

Saída esperada na demonstração (trecho): `Estado após desfazer o cancelamento: AGENDADA`, `Rejeitado: Conflito de horário: ...`, `Consulta em horário ocupado foi aceita? false`, `Fila processada: 1 aceito(s), 1 rejeitado(s) no total` e `Consultas na agenda: 2`.

---

## Mediator — Comunicação entre setores

**Problema:** `ComunicacaoService.enviar` apenas imprimia `"de -> para: mensagem"`. Não existiam setores como objetos, nem validação de destino, nem controle de disponibilidade, nem histórico. Se os setores se comunicassem diretamente, cada um precisaria conhecer todos os outros (acoplamento N×N).

**Solução:** os setores (`Setor`) só conhecem a interface `ClinicaMediator`; o roteamento e as regras ficam concentrados em `CentralDeComunicacao`. Código em `src/br/edu/clinica/mediator/`.

| Papel GoF | Classe |
|---|---|
| Mediator | `ClinicaMediator` (interface) |
| ConcreteMediator | `CentralDeComunicacao` |
| Colleague | `Setor` (abstrata) |
| ConcreteColleague | `Recepcao`, `Laboratorio`, `Farmacia` |
| Client | `ComunicacaoService` |

Classes de apoio: `Mensagem` (record), `ComunicacaoInvalidaException`.
Classes modificadas: `ComunicacaoService` (monta a central e delega ao mediador; `enviar` agora retorna `boolean`) e `NotificacaoController` (demonstra envio, broadcast, setor indisponível e destino inexistente).

Regras centralizadas no mediador: destino deve existir; setor não envia para si mesmo; remetente deve estar registrado; setor indisponível não recebe; nomes duplicados são recusados; mensagens entregues vão para o histórico.

**Verificar:**

```bash
java -cp out br.edu.clinica.mediator.ClinicaMediatorTest   # 13 testes
java -cp out br.edu.clinica.main.ClinicaMain                # seção "Mediator — Comunicação entre setores"
```

Saída esperada na demonstração (trecho): `Aviso geral entregue a 2 setor(es)`, `Entregue à farmácia fechada? false`, `Comunicação rejeitada: Setor inexistente: 'Radiologia'` e `Mensagens no histórico da central: 4`.

---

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

---

## Template Method — Processamento de pagamentos (Python)

**Problema:** cada forma de pagamento (Pix, crédito, débito) repetiria o mesmo fluxo — validar o valor, iniciar, validar o pagamento, executar e confirmar — e só o passo de execução muda de uma para outra.

**Solução:** a classe base `Pagamento` define o esqueleto do algoritmo em `processar(valor)` e deixa para as subclasses apenas o passo que varia, `executar(valor)`. Código em `template_method.py`.

| Papel GoF | Classe / método |
|---|---|
| AbstractClass | `Pagamento` |
| TemplateMethod | `Pagamento.processar` |
| Passo com implementação padrão (hook) | `validar`, `confirmar` |
| Passo abstrato (primitive operation) | `executar` (lança `NotImplementedError`) |
| ConcreteClass | `Pix`, `Credito`, `Debito` |

Regra do esqueleto: valor menor ou igual a zero é rejeitado (`Valor inválido.`) antes de qualquer passo; a ordem fixa é `validar` → `executar` → `confirmar`.

**Verificar:**

```bash
python template_method.py
# Escolha: 2
# Valor: R$ 150
```

Saída esperada (trecho): `Validando pagamento...`, `Crédito de R$ 150.00 aprovado!` e `Pagamento confirmado!`.
