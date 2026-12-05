# Análisis de cobranza de cartera

Caso reproducible en Python y SQLite sobre la recuperación a 30 días. El análisis identifica qué productos y tramos de mora concentran el mayor saldo vencido y cuánto se recupera en los 30 días siguientes al corte.

El generador crea 1.200 cuentas sintéticas y sus historiales de pago. Los importes están en soles peruanos (PEN). El proyecto usa exclusivamente datos simulados y se ejecuta sin servidor de base de datos ni credenciales.

## Cómo ejecutar el análisis

Desde la raíz del repositorio, usa Python 3.10 o superior.

```bash
python3 analysis.py
python3 -m unittest -v
```

Abre el [notebook de análisis](collections_analysis.ipynb) para seguir el flujo y ver los resultados guardados. Para volver a ejecutarlo en Jupyter, abre el notebook desde esta carpeta y elige un entorno de Python. El análisis usa la biblioteca estándar de Python.

## Resultados con la semilla predeterminada

Al 30 de septiembre de 2026, 1.115 cuentas tenían **S/ 2,14 millones** en saldos vencidos. En los 30 días siguientes, los pagos simulados sumaron **S/ 623 668,55**, el **29,1 %** del saldo inicial.

| Días de mora | Cuentas vencidas | Saldo inicial (S/) | Recuperado en 30 días (S/) | Tasa de recuperación |
| --- | ---: | ---: | ---: | ---: |
| 1–30 | 290 | 557 058,80 | 241 907,85 | 43,4 % |
| 31–60 | 268 | 517 913,00 | 169 183,25 | 32,7 % |
| 61–90 | 271 | 532 239,60 | 128 844,85 | 24,2 % |
| 91+ | 286 | 534 945,00 | 83 732,60 | 15,7 % |

El tramo de 91 días o más parte de un saldo vencido parecido al del tramo de 1 a 30 días y recupera cerca de un tercio del importe. El generador reduce la probabilidad de pago a medida que aumenta la mora para ilustrar cómo se comparan los tramos.

## Definición de los indicadores

- **Saldo inicial:** importe vencido a la fecha de corte después de descontar los pagos registrados hasta ese día. Se excluyen las cuentas que ya quedaron saldadas.
- **Importe recuperado:** pagos posteriores al corte y hasta el día 30, con un tope igual al saldo inicial de cada cuenta.
- **Tasa de recuperación:** importe recuperado total dividido entre el saldo inicial total del tramo. El cálculo pondera cada cuenta según su saldo.

El [programa en Python](analysis.py) genera el historial de pagos y ejecuta el informe. La [consulta SQL](recovery_by_segment.sql) aplica el corte y agrupa los resultados por producto y días de mora. Las [pruebas](test_analysis.py) cubren los límites de fechas, la exclusión de cuentas saldadas y el tope del importe recuperado.
