class Pagamento:

    def processar(self, valor):
        if valor <= 0:
            print("Valor inválido.")
            return

        print("Iniciando pagamento...")
        self.validar()
        self.executar(valor)
        self.confirmar()

    def validar(self):
        print("Validando pagamento...")

    def executar(self, valor):
        raise NotImplementedError

    def confirmar(self):
        print("Pagamento confirmado!")


class Pix(Pagamento):

    def executar(self, valor):
        print(f"Pix de R$ {valor:.2f} realizado!")


class Credito(Pagamento):

    def executar(self, valor):
        print(f"Crédito de R$ {valor:.2f} aprovado!")


class Debito(Pagamento):

    def executar(self, valor):
        print(f"Débito de R$ {valor:.2f} aprovado!")


formas = {
    "1": Pix(),
    "2": Credito(),
    "3": Debito()
}

print("1 - Pix")
print("2 - Crédito")
print("3 - Débito")

opcao = input("Escolha: ")
valor = float(input("Valor: R$ "))

if opcao in formas:
    formas[opcao].processar(valor)
else:
    print("Opção inválida.")
