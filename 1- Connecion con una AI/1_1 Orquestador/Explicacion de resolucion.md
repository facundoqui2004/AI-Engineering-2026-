# **Simulación de orquestador concurrente de Modelos de IA con asyncio**

El ejercicio solicitaba:  
Simulación de un backend en Python que consulta múltiples modelos de IA de forma concurrente, aplicando control de flujo y manejo de tiempos de espera para garantizar resiliencia.   
Realice el ejercicio siguiendo el ejemplo suministrado en el material del curso.  
El archivo de [EjercioOpcional.py](http://EjercioOpcional.py) cumple con lo que sería una ejecución única, lanzando 10 tareas con un timeout global de 2 segs  y mostrando cuando inicia en cada llamada y capturando  ‘TimeoutError’, pero como me parecía muy pesado ir probando uno por uno hasta encontrar un caso exitoso, por lo que encapsule la simulación de 10 tareas para que se pueda realizar en N corridas de simulación y poder hacer un análisis en base a métricas de éxito y fracaso dentro de [EjecicioOpcionalConCorridasdeSimu.py](http://EjecicioOpcionalConCorridasdeSimu.py) haciendo 10 corridas de simulacion.

## **Cuestiones que tuve**

Al trabajar con tiempos de esperas definidos en las funciones de cada una de las corrutinas de llamadas a cada uno de los modelos antes usaba:  
latency \= random.uniform(0.9, 2.5)   
números que capaz eran demasiado grandes para un timeout de 2 segundos por ya que seguia mas o menos el ejemplo, pero los decidí bajar  en cada una para poder cumplir este requisito, no se si considera bien o si entendi mal el enunciado en base a lo que es el   
“**Resiliencia:** Añade un asyncio.timeout de 2 segundos a la ejecución total. Si alguna llamada tarda más, el programa debe capturar la excepción y mostrar un mensaje de error sin detenerse.  
“