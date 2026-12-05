import math
import sympy as sp

from langchain_core.tools import tool


s = sp.Symbol("s", real=True)


def validar_coeficientes(coeficientes, nombre):

    if not isinstance(coeficientes, list):
        raise ValueError(f"{nombre} debe ser una lista")

    if not 1 <= len(coeficientes) <= 7:
        raise ValueError(
            f"{nombre}: longitud fuera del alcance"
        )

    for valor in coeficientes:

        if type(valor) not in (int, float):
            raise ValueError(
                f"{nombre}: coeficiente no numerico"
            )

        if not math.isfinite(valor):
            raise ValueError(
                f"{nombre}: coeficiente no finito"
            )

        if abs(valor) > 1000000:
            raise ValueError(
                f"{nombre}: coeficiente fuera de rango"
            )

    if coeficientes[0] == 0:
        raise ValueError(
            f"{nombre}: coeficiente principal nulo"
        )


def construir_polinomio(coeficientes):

    grado = len(coeficientes) - 1

    return sp.Poly(
        sum(
            sp.Rational(str(valor)) * s**(grado - i)
            for i, valor in enumerate(coeficientes)
        ),
        s
    )


def verificar_hurwitz(polinomio):
    """Verifica estabilidad mediante determinantes de Hurwitz."""

    grado = polinomio.degree()

    if grado == 0:
        return True

    coef = polinomio.monic().all_coeffs()

    matriz = sp.Matrix(
        grado,
        grado,
        lambda i, j: (
            coef[2*j - i + 1]
            if 0 <= 2*j - i + 1 <= grado
            else 0
        )
    )

    determinantes = [
        matriz[:k, :k].det()
        for k in range(1, grado + 1)
    ]

    return all(
        determinante > 0
        for determinante in determinantes
    )


def representar_resultado(valor):
    """Convierte resultados simbolicos en texto JSON compatible."""

    if valor in (sp.oo, -sp.oo):
        return "No acotado"

    if valor in (sp.zoo, sp.nan):
        return "Indeterminado"

    return str(sp.simplify(valor))


@tool
def verificar_ejercicio_control(
    numerador: list[float],
    denominador: list[float]
) -> dict:
    """Analiza un sistema continuo SISO con realimentacion
    unitaria negativa.

    Recibe los coeficientes del numerador y denominador
    en orden descendente de potencias de s.

    Calcula el tipo de sistema, estabilidad del lazo
    cerrado, coeficientes estaticos y errores en estado
    estacionario para entradas unitarias.

    Solo admite funciones propias y de grado maximo seis.
    """

    validar_coeficientes(numerador, "Numerador")
    validar_coeficientes(denominador, "Denominador")

    N = construir_polinomio(numerador)
    D = construir_polinomio(denominador)

    if N.degree() > D.degree():
        raise ValueError(
            "La funcion de transferencia debe ser propia"
        )

    G = sp.cancel(N.as_expr() / D.as_expr())

    num_min, den_min = sp.fraction(G)

    N_min = sp.Poly(num_min, s)
    D_min = sp.Poly(den_min, s)

    caracteristico = sp.Poly(
        D_min.as_expr() + N_min.as_expr(),
        s
    )

    if caracteristico.is_zero:
        raise ValueError(
            "Polinomio caracteristico invalido"
        )

    if caracteristico.degree() != D_min.degree():
        raise ValueError(
            "Configuracion de lazo cerrado no admitida"
        )

    # Determinar el tipo de sistema
    tipo = 0
    auxiliar = D_min

    while auxiliar.eval(0) == 0:

        auxiliar = auxiliar.exquo(sp.Poly(s, s))
        tipo += 1

    # Estabilidad del modelo minimo
    estable = verificar_hurwitz(caracteristico)

    resultado = {
        "funcion_transferencia": str(G),
        "tipo_sistema": tipo,
        "polinomio_caracteristico": str(
            caracteristico.as_expr()
        ),
        "lazo_cerrado_estable": estable,
        "metodo_estabilidad": "Hurwitz",
        "modelo": "SISO minimo, realimentacion unitaria"
    }

    if not estable:

        resultado["estado"] = "NO_ESTABLE"
        resultado["error_estado_estacionario"] = (
            "No aplicable: lazo cerrado no estable"
        )

        return resultado

    # Calcular coeficientes estaticos
    Kp = sp.limit(G, s, 0, dir="+")
    Kv = sp.limit(s * G, s, 0, dir="+")
    Ka = sp.limit(s**2 * G, s, 0, dir="+")

    # Calcular errores mediante limite directo
    error_escalon = sp.limit(
        1 / (1 + G), s, 0, dir="+"
    )

    error_rampa = sp.limit(
        1 / (s * (1 + G)), s, 0, dir="+"
    )

    error_parabola = sp.limit(
        1 / (s**2 * (1 + G)), s, 0, dir="+"
    )

    resultado.update({
        "estado": "VALIDADO",
        "Kp": representar_resultado(Kp),
        "Kv": representar_resultado(Kv),
        "Ka": representar_resultado(Ka),
        "error_escalon": representar_resultado(
            error_escalon
        ),
        "error_rampa": representar_resultado(
            error_rampa
        ),
        "error_parabola": representar_resultado(
            error_parabola
        )
    })

    return resultado