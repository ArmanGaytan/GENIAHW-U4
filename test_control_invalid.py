from control_tools import verificar_ejercicio_control


casos = [
    {
        "nombre": "Denominador nulo",
        "numerador": [10],
        "denominador": [0]
    },
    {
        "nombre": "Denominador vacio",
        "numerador": [10],
        "denominador": []
    },
    {
        "nombre": "Funcion de transferencia impropia",
        "numerador": [1, 2, 3],
        "denominador": [1, 4]
    },
    {
        "nombre": "Coeficiente fuera de rango",
        "numerador": [1000001],
        "denominador": [1, 2]
    },
    {
        "nombre": "Grado superior al permitido",
        "numerador": [10],
        "denominador": [1, 2, 3, 4, 5, 6, 7, 8]
    },
    {
        "nombre": "Entrada no numerica",
        "numerador": ["texto"],
        "denominador": [1, 2]
    }
]


def test_entradas_invalidas():

    aprobados = 0

    print("=" * 60)
    print("GENIAHW-U4 - Validacion de entradas")
    print("=" * 60)

    for caso in casos:

        print("\nCASO:", caso["nombre"])

        try:

            verificar_ejercicio_control.invoke({
                "numerador": caso["numerador"],
                "denominador": caso["denominador"]
            })

        except ValueError as error:

            print("Entrada rechazada correctamente")
            print("Motivo:", str(error))
            print("RESULTADO: PRUEBA SUPERADA")

            aprobados += 1

        else:

            raise AssertionError(
                "Se acepto una entrada invalida"
            )

    print("\n" + "=" * 60)
    print(f"Pruebas superadas: {aprobados}/{len(casos)}")
    print("=" * 60)


if __name__ == "__main__":
    test_entradas_invalidas()