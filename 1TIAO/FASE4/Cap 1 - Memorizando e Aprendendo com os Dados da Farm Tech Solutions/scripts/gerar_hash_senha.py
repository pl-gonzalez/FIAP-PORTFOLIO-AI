
from getpass import getpass

import bcrypt


senha = getpass("Digite a senha de acesso: ")

confirmacao = getpass("Confirme a senha: ")


if senha != confirmacao:

    print("As senhas não coincidem.")
    raise SystemExit(1)


if len(senha) < 12:

    print("Utilize pelo menos 12 caracteres.")
    raise SystemExit(1)


if len(senha.encode("utf-8")) > 72:

    print("A senha deve possuir até 72 bytes.")
    raise SystemExit(1)


hash_senha = bcrypt.hashpw(
    senha.encode("utf-8"),
    bcrypt.gensalt(rounds=12)
)


print("\nHash gerado com sucesso:\n")

print(hash_senha.decode("utf-8"))
