import os
import shutil
from pathlib import Path
import ctypes

def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def tamanho_legivel(bytes_size: int) -> str:
    for unidade in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_size < 1024:
            return f"{bytes_size:.2f} {unidade}"
        bytes_size /= 1024
    return f"{bytes_size:.2f} PB"


def analisar_pasta(caminho: Path):
    if not caminho.exists():
        print(f"{caminho} (não existe)\n")
        return 0, 0, 0

    total_size = 0
    arquivos = 0
    pastas = 0

    for item in caminho.rglob("*"):
        try:
            if item.is_file():
                arquivos += 1
                total_size += item.stat().st_size
            elif item.is_dir():
                pastas += 1
        except (PermissionError, FileNotFoundError):
            continue

    print(f"{caminho}")
    print(f" Tamanho total: {tamanho_legivel(total_size)} ({total_size:,} bytes)")
    print(f" Arquivos: {arquivos}")
    print(f" Pastas:   {pastas}")
    print(f" Total:    {arquivos + pastas}\n")

    return total_size, arquivos, pastas


def limpar_pasta(caminho: Path) -> int:
    if not caminho.exists():
        print(f"Pasta não encontrada: {caminho}")
        return 0

    tamanho_antes, _, _ = analisar_pasta(caminho)

    if tamanho_antes == 0:
        print("→ Pasta já está vazia\n")
        return 0

    confirm = input(" Confirmar limpeza desta pasta? (s/N): ").lower()
    if confirm != "s":
        print("→ Limpeza cancelada\n")
        return 0

    liberado = 0

    for item in caminho.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                size = item.stat().st_size
                item.unlink()
                liberado += size
            elif item.is_dir():
                size = sum(
                    f.stat().st_size for f in item.rglob("*") if f.is_file()
                )
                shutil.rmtree(item, ignore_errors=True)
                liberado += size
        except (PermissionError, FileNotFoundError):
            continue

    print(f"→ Liberado: {tamanho_legivel(liberado)}\n")
    return liberado

TEMP = Path(os.environ.get("TEMP", ""))
LOCAL_TEMP = Path.home() / "AppData" / "Local" / "Temp"

pastas = [
    Path(r"C:\Windows\Temp"),
    Path(r"C:\Windows\Prefetch"),
    Path(r"C:\Windows\SoftwareDistribution\Download"),
    TEMP,
    LOCAL_TEMP,
]

limpar_tela()

print("LIMPADOR DE ARQUIVOS TEMPORÁRIOS\n")

if not is_admin():
    print("AVISO: Execute como ADMINISTRADOR para melhores resultados.\n")

print("1) MOSTRAR arquivos")
print("2) LIMPAR arquivos")
print("3) MOSTRAR e depois LIMPAR")

op = input("\nEscolha: ").strip()

total_liberado = 0

if op == "1":
    print("\n=== ANALISANDO ===\n")
    for pasta in pastas:
        analisar_pasta(pasta)

elif op == "2":
    print("\n=== LIMPEZA ===\n")
    for pasta in pastas:
        total_liberado += limpar_pasta(pasta)

elif op == "3":
    print("\n=== ANALISANDO ===\n")
    for pasta in pastas:
        analisar_pasta(pasta)

    input("\nPressione ENTER para iniciar a limpeza...\n")

    for pasta in pastas:
        total_liberado += limpar_pasta(pasta)

else:
    print("\nOpção inválida")
    exit()

print(f"\nTOTAL LIBERADO: {tamanho_legivel(total_liberado)}")