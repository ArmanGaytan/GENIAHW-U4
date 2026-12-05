import json

from control_tools import verificar_ejercicio_control


casos = [
    {
        "nombre": "Sistema tipo 0",
        "numerador": [10],
        "denominador": [1, 2, 5],
        "tipo_esperado": 0,
        "estable_esperado": True,
        "valores_esperados": {
            "Kp": "2",
            "Kv": "0",
            "Ka": "0",
            "error_escalon": "1/3",
            "error_rampa": "No acotado",
            "error_parabola": "No acotado"
        }
    },
    {
        "nombre": "Sistema tipo 1",
        "numerador": [12],
        "denominador": [1, 6, 8, 0],
        "tipo_esperado": 1,
        "estable_esperado": True,
        "valores_esperados": {
            "Kv": "3/2",
            "Ka": "0",
            "error_escalon": "0",
            "error_rampa": "2/3",
            "error_parabola": "No acotado"
        }
    },
    {
        "nombre": "Sistema tipo 2",
        "numerador": [3, 2],
        "denominador": [1, 4, 0, 0],
        "tipo_esperado": 2,
        "estable_esperado": True,
        "valores_esperados": {
            "Ka": "1/2",
            "error_escalon": "0",
            "error_rampa": "0",
            "error_parabola": "2"
        }
    },
    {
        "nombre": "Sistema inestable",
        "numerador": [100],
        "denominador": [1, 6, 8, 0],
        "tipo_esperado": 1,
        "estable_esperado": False,
        "valores_esperados": {
            "estado": "NO_ESTABLE"
        }
    }
]


def test_sistemas():

    aprobados = 0

    for caso in casos:

        print("\n" + "=" * 60)
        print("CASO:", caso["nombre"])
        print("=" * 60)

        resultado = verificar_ejercicio_control.invoke({
            "numerador": caso["numerador"],
            "denominador": caso["denominador"]
        })

        print(json.dumps(
            resultado,
            indent=2,
            ensure_ascii=False
        ))

        assert (
            resultado["tipo_sistema"]
            == caso["tipo_esperado"]
        )

        assert (
            resultado["lazo_cerrado_estable"]
            == caso["estable_esperado"]
        )

        for campo, esperado in (
            caso["valores_esperados"].items()
        ):

            assert resultado[campo] == esperado, (
                f"{campo}: esperado {esperado}, "
                f"obtenido {resultado[campo]}"
            )

        print("RESULTADO: PRUEBA SUPERADA")

        aprobados += 1

    print("\n" + "=" * 60)
    print(f"Pruebas superadas: {aprobados}/{len(casos)}")
    print("=" * 60)


if __name__ == "__main__":
    test_sistemas()