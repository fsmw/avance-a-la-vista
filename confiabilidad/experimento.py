"""Ensayo sintético de cumplimiento de plazo. Sin conexión con la operación."""
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss


@dataclass(frozen=True)
class Promesa:
    obra: int
    emision: date
    meta: date
    aceptacion: date
    capacidad: float
    dotacion: float
    suministro: bool
    bloqueo: bool

    def entradas(self):
        # Solo antecedentes disponibles al emitir la promesa.
        return [self.capacidad, self.dotacion, int(self.suministro), int(self.bloqueo)]

    def cumplida(self):
        return int(self.aceptacion <= self.meta)


def simular(semilla=1701):
    rng = Random(semilla)
    for obra in range(60):
        inicio = date(2027, 1, 1) + timedelta(days=10 * obra)
        efecto_obra = rng.uniform(0.88, 1.12)
        for dia in range(30):
            emision = inicio + timedelta(days=dia)
            horizonte = rng.randint(7, 28)
            capacidad = rng.uniform(0.7, 1.6)
            dotacion = rng.choice([0.6, 0.8, 1.0])
            suministro = rng.random() < 0.8
            bloqueo = rng.random() < 0.25
            # El cierre se simula después de congelar los indicadores.
            espera = (0 if suministro else rng.randint(0, 6))
            espera += rng.randint(1, 5) if bloqueo else 0
            productividad = efecto_obra * rng.lognormvariate(0, 0.19)
            dias = round(horizonte / (capacidad * dotacion * productividad))
            yield Promesa(obra, emision, emision + timedelta(days=horizonte),
                          emision + timedelta(days=espera + dias),
                          capacidad, dotacion, suministro, bloqueo)


def separar(filas):
    grupos = [[p for p in filas if a <= p.obra < b]
              for a, b in [(0, 36), (36, 48), (48, 60)]]
    for anterior, siguiente in zip(grupos, grupos[1:]):
        corte = min(p.emision for p in siguiente)
        anterior[:] = [p for p in anterior if p.meta < corte]
    return grupos


def evaluar():
    entrenamiento, calibracion, prueba = separar(list(simular()))
    modelo = LogisticRegression().fit([p.entradas() for p in entrenamiento],
                                      [p.cumplida() for p in entrenamiento])

    def puntuaciones(grupo):
        return modelo.decision_function([p.entradas() for p in grupo]).reshape(-1, 1)

    ajuste = LogisticRegression().fit(puntuaciones(calibracion),
                                      [p.cumplida() for p in calibracion])
    probabilidades = ajuste.predict_proba(puntuaciones(prueba))[:, 1]
    observado = [p.cumplida() for p in prueba]
    tasa = sum(p.cumplida() for p in entrenamiento) / len(entrenamiento)
    print("SIMULACIÓN SINTÉTICA | Solo para pruebas de desarrollo")
    print("Entrenamiento, calibración y prueba:", *map(len, (entrenamiento, calibracion, prueba)))
    print("Brier de frecuencia histórica:", round(brier_score_loss(observado, [tasa]*len(prueba)), 4))
    print("Brier del modelo:", round(brier_score_loss(observado, probabilidades), 4))
    print("Intervalo | Casos | Índice medio | Cumplimiento simulado (%)")
    for tramo in range(5):
        casos = [(p, y) for p, y in zip(probabilidades, observado) if min(int(p*5), 4) == tramo]
        if casos:
            prob, real = zip(*casos)
            print(f"{20*tramo:02}-{20*(tramo+1):02} | {len(casos)} | "
                  f"{100*sum(prob)/len(casos):.1f} | {100*sum(real)/len(casos):.1f}")


if __name__ == "__main__":
    evaluar()
