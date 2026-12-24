from dataclasses import dataclass, field


# ==========================================
# 1. Jerarquía de excepciones del dominio
# ==========================================
class ErrorTallerNavidad(Exception):
    """Excepción base para errores de negocio en el Taller de Santa."""

    def __init__(self, mensaje: str, codigo: str = "NAVIDAD_ERR"):
        super().__init__(mensaje)
        self.codigo = codigo


class StockJugueteAgotadoError(ErrorTallerNavidad):
    """Se lanza cuando no hay unidades disponibles de un juguete."""

    def __init__(self, juguete: str, solicitado: int, disponible: int):
        self.juguete = juguete
        self.solicitado = solicitado
        self.disponible = disponible
        super().__init__(
            f"Stock insuficiente para '{juguete}': solicitado {solicitado}, "
            f"disponible {disponible}.",
            codigo="STOCK_AGOTADO",
        )


class TrineoSobrecargadoError(ErrorTallerNavidad):
    """Se lanza cuando cargar un regalo excede la capacidad máxima del trineo."""

    def __init__(self, regalo: str, peso_kg: float, capacidad_restante_kg: float):
        self.regalo = regalo
        self.peso_kg = peso_kg
        self.capacidad_restante_kg = capacidad_restante_kg
        super().__init__(
            f"El trineo no soporta '{regalo}' ({peso_kg:.2f} kg). "
            f"Capacidad restante: {capacidad_restante_kg:.2f} kg.",
            codigo="TRINEO_SOBRECARGADO",
        )


# ==========================================
# 2. Entidades con invariantes y métodos
# ==========================================
@dataclass
class Regalo:
    nombre: str
    destinatario: str
    peso_kg: float

    def __post_init__(self) -> None:
        if not self.nombre or not self.nombre.strip():
            raise ValueError("El nombre del regalo no puede estar vacío.")
        if not self.destinatario or not self.destinatario.strip():
            raise ValueError("El destinatario del regalo no puede estar vacío.")
        if self.peso_kg <= 0:
            raise ValueError("El peso del regalo debe ser mayor a 0 kg.")


@dataclass
class TallerSanta:
    inventario: dict[str, int] = field(default_factory=dict)

    def registrar_stock(self, juguete: str, cantidad: int) -> None:
        if cantidad < 0:
            raise ValueError("La cantidad de stock inicial no puede ser negativa.")
        self.inventario[juguete] = self.inventario.get(juguete, 0) + cantidad

    def despachar_juguete(self, juguete: str, destinatario: str, peso_kg: float, cantidad: int = 1) -> Regalo:
        if cantidad <= 0:
            raise ValueError("La cantidad a despachar debe ser mayor a cero.")
        disponible = self.inventario.get(juguete, 0)
        if cantidad > disponible:
            raise StockJugueteAgotadoError(juguete, cantidad, disponible)

        regalo = Regalo(nombre=juguete, destinatario=destinatario, peso_kg=peso_kg)
        self.inventario[juguete] = disponible - cantidad
        return regalo


class Trineo:
    def __init__(self, capacidad_max_kg: float):
        if capacidad_max_kg <= 0:
            raise ValueError("La capacidad máxima del trineo debe ser mayor a 0 kg.")
        self.capacidad_max_kg = capacidad_max_kg
        self.peso_actual_kg = 0.0
        self.carga: list[Regalo] = []

    @property
    def capacidad_restante_kg(self) -> float:
        return self.capacidad_max_kg - self.peso_actual_kg

    def cargar_regalo(self, regalo: Regalo) -> None:
        if regalo.peso_kg > self.capacidad_restante_kg:
            raise TrineoSobrecargadoError(
                regalo=regalo.nombre,
                peso_kg=regalo.peso_kg,
                capacidad_restante_kg=self.capacidad_restante_kg,
            )
        self.carga.append(regalo)
        self.peso_actual_kg += regalo.peso_kg


# ==========================================
# 3. Código cliente (try/except/else/finally)
# ==========================================
def ejecutar_simulacion_nochebuena() -> None:
    taller = TallerSanta()
    taller.registrar_stock("Bicicleta", 5)
    taller.registrar_stock("Tren de madera", 5)
    taller.registrar_stock("Muñeca", 5)
    trineo = Trineo(capacidad_max_kg=30.0)

    solicitudes = [
        ("Bicicleta", "Lucía", 11.0, 1),       # Válida
        ("Tren de madera", "Mateo", 6.0, 1),  # Dispara TrineoSobrecargadoError
        ("Bicicleta", "Sofía", 4.0, 2),       # Dispara StockJugueteAgotadoError
        ("Muñeca", "Elena", 2.0, 1),         # Dispara ValueError en __post_init__
    ]

    for juguete, destinatario, peso, cantidad in solicitudes:
        print(f"\n--- Procesando: {cantidad}x {juguete} para {destinatario} ---")
        try:
            regalo = taller.despachar_juguete(juguete, destinatario, peso, cantidad)
            trineo.cargar_regalo(regalo)
        except ValueError as e:
            print(f"[DATOS INVÁLIDOS] {e}")
        except ErrorTallerNavidad as e:
            print(f"[{e.codigo}] {e}")
        else:
            print(
                f"[CARGADO] Listo para {regalo.destinatario}. "
                f"Peso en trineo: {trineo.peso_actual_kg:.2f}/{trineo.capacidad_max_kg:.2f} kg."
            )
        finally:
            print("Verificación de turno completada.")

    print(f"\nResumen final del trineo: {len(trineo.carga)} regalo(s) cargados.")


if __name__ == "__main__":
    ejecutar_simulacion_nochebuena()
