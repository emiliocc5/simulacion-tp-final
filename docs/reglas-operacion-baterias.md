# Reglas de carga, descarga y espera de las baterías (borrador)

Documento de trabajo para definir las políticas de operación (variable de control **RO**). La notación es la de la propuesta.

## Notación (por hora t y provincia i)

| Símbolo | Significado |
|---|---|
| D | demanda de la provincia en la hora (DEPᵢ), MW |
| D̂(h) | demanda pronosticada para la hora h del día: perfil esperado según estación y tipo de día, **no** la demanda ya generada |
| EA | energía almacenada (MWh) |
| CE | capacidad efectiva, ya degradada (MWh) |
| EAmin | piso de energía: no se descarga por debajo (por ejemplo, 10 % de CE) |
| PM | potencia máxima de carga y de descarga (MW) |
| ηc, ηd | eficiencias vigentes de carga y de descarga |
| Pc, Pd | potencia de carga (tomada de la red) y de descarga (entregada a la red) en la hora |
| DN | demanda neta que abastece la red: DN = D − Pd + Pc |

Con Δt = 1 h, la potencia (MW) y la energía de esa hora (MWh) valen lo mismo.

## Límites físicos (valen para todas las reglas)

- **Descarga máxima:** Pd_max = min(PM, (EA − EAmin) · ηd). Para entregar Pd, la batería pierde Pd / ηd de energía.
- **Carga máxima:** Pc_max = min(PM, (CE − EA) / ηc). Al tomar Pc de la red, la batería gana Pc · ηc.
- **Nunca carga y descarga en la misma hora.**
- **La carga no puede crear un pico nuevo:** D + Pc ≤ UDᵢ.
- **Espera:** si no se cumple ninguna condición de carga o descarga, Pc = Pd = 0 y EA no cambia (no se modela autodescarga).

## Reglas a comparar

### A. Por horario (regla base)

Es lo que haría un operador sin información: sirve como escenario de referencia.

- Carga en una ventana fija de madrugada, por ejemplo de 0 a 6 h: Pc = min(Pc_max, UDᵢ − D).
- Descarga en la ventana del pico, por ejemplo de 18 a 23 h en verano y de 19 a 22 h en invierno. Reparte la energía en las horas que quedan de la ventana: Pd = min(Pd_max, (EA − EAmin) · ηd / horas restantes).
- El resto del día, espera.

### B. Por umbral de demanda (recorte de picos)

```
si D > UDᵢ:                       descarga Pd = min(D − UDᵢ, Pd_max)
si no, si D < UCᵢ y EA < CE:      carga    Pc = min(UCᵢ − D, Pc_max)
si no:                            espera
```

- **Calibración inicial:** UDᵢ = percentil 90 de la demanda histórica de la provincia en esa estación; UCᵢ = percentil 30. Después se barren otros valores como escenarios.
- **Debilidad:** con un umbral fijo, en los días suaves la batería no se usa y en los días extremos se agota a mitad del pico (lo mide PDAᵢ).

### B2. Umbral dinámico diario (mejora de B)

Al inicio de cada día se calcula, con el pronóstico D̂, el umbral más bajo que la energía disponible puede sostener:

```
Buscar U* tal que  Σₕ min(PM, max(0, D̂(h) − U*))  =  (EA − EAmin) · ηd
```

Se resuelve por bisección. Durante el día se aplica la regla B con UDᵢ = max(U*, UDᵢ mínimo), y el umbral se recalcula cada hora con el pronóstico de las horas que faltan. Así la batería reparte la energía en todo el pico en lugar de gastarla en las primeras horas.

### C. Por CMO (arbitraje)

```
si CMO < CMOc y EA < CE:   carga    Pc = min(Pc_max, UDᵢ − D)
si CMO > CMOd:             descarga Pd = Pd_max
si no:                     espera
```

- Solo conviene si CMOd · ηc · ηd > CMOc: por las pérdidas, la energía tiene que venderse más cara de lo que se compró.
- Como el CMO tiene estacionalidad, es mejor definir CMOc y CMOd como percentiles del CMO pronosticado del día (por ejemplo P25 y P75) que como valores fijos.
- **Riesgo:** maximiza el beneficio (BNM), pero puede descargar fuera del pico de demanda.

### D. Híbrida (candidata a escenario "mejor")

- **Descarga:** por demanda, con la regla B2. Prioriza el objetivo principal del TP.
- **Carga:** por precio. Se calcula la energía que falta para llenar la batería y se carga en las horas más baratas según el CMO pronosticado entre el fin del pico y el próximo pico, respetando D + Pc ≤ UDᵢ.

## Carga anticipada

Antes del pico de un día exigente:

1. Con D̂ se estima la energía necesaria: E_nec = Σₕ max(0, D̂(h) − UDᵢ) / ηd.
2. Si EA < E_nec, se carga en las horas previas al pico de menor demanda pronosticada o menor CMO, aunque D > UCᵢ, siempre que D + Pc ≤ UDᵢ.
3. Durante esas horas no se descarga (**espera forzada**) para no consumir la reserva del pico.

## Intercambio entre provincias

Se resuelve después de las decisiones locales de cada hora, a un solo salto (solo entre provincias vecinas):

1. **Déficit de la provincia i:** Fᵢ = max(0, D − Pd − UDᵢ), lo que sigue por encima del umbral después de su propia descarga.
2. **Donante j habilitado si:** es vecina de i, no está en su propio pico (D_j ≤ UD_j) y EA_j > Rⱼ · CE_j.
3. **Transferencia** (MW que salen de la batería j):
   T = min(Fᵢ / ηt, (EA_j − Rⱼ · CE_j) · ηd, PM_j − Pd_j, L_ji)
   La provincia i recibe T · ηt; la batería j pierde T / ηd.
4. **Orden:** primero las provincias con mayor déficit; cada una toma primero del vecino con más energía disponible.

## Degradación (lineal por ciclo equivalente)

Al final de cada hora:

- ΔNC = energía descargada en la hora / CA (un ciclo equivalente es descargar una vez la capacidad nominal).
- CE = CA · (1 − TDC · NC)
- ηc = ηc₀ · (1 − TDE · NC) y ηd = ηd₀ · (1 − TDE · NC)
- Si CE baja de EA, se recorta EA a CE.

## Orden de cálculo dentro de cada Δt

1. Generar D de cada provincia y el CMO.
2. Actualizar el pronóstico de las horas que faltan del día (y U* en las reglas B2 y D).
3. Decidir carga, descarga o espera en cada provincia según RO.
4. Resolver los intercambios entre provincias.
5. Actualizar EA.
6. Aplicar la degradación.
7. Calcular DN y actualizar los acumuladores de resultados.

## Condiciones iniciales sugeridas

- EA = 50 % de CA, NC = 0, CE = CA, ηc = ηc₀ y ηd = ηd₀.
- Horizonte: un año por réplica (8.760 h), con N réplicas por escenario y números aleatorios comunes entre escenarios, como en el TP5.

## Decisiones pendientes del grupo

- Qué reglas entran efectivamente en el TP. Sugerencia: A (actual), B, D (mejor) y un escenario peor de demanda alta.
- Valores de EAmin, eficiencias, tasas de degradación y costos (buscar fuentes de BESS de litio).
- Si el intercambio usa un solo salto o permite recorrer la red.
