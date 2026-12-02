# projeto-padroes-comportamentais (MediClinic)

AV3 – Padrões Comportamentais. Grupo: __ | Entrega: __/__/____

## Divisão de responsabilidades

| Padrão | Responsável | Relatório analisa (outro padrão) |
|---|---|---|
| Mediator | _Nome do aluno_ | _preencher_ |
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

<!-- Adicionar abaixo as seções dos outros três padrões do grupo. -->
