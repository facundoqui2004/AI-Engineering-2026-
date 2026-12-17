---
name: plan-revision
description: Escribe PLAN.md, el plan de revisión paso a paso del código ya escrito, a partir de SPEC.md e INFORME.md. Usar después de @spec y antes de @spec-hallazgo.
---

# Escribir el plan de revisión

Tu trabajo es escribir `PLAN.md`. **No escribas código y no arregles nada todavía.**

> Si el agente tiene **modo Plan** (OpenCode: tecla Tab → *Plan*), primero se conversa el plan ahí,
> sin tocar archivos. Cuando está acordado, se pasa a **modo Build** y se corre `@plan-revision` para escribirlo.

1. Leé `SPEC.md`, `AGENTS.md` y, si existe, `INFORME.md`, completos.
   Si falta `SPEC.md`, pará y pedí que primero se use `@spec`.
2. Listá la carpeta de verdad antes de escribir: el plan se arma sobre los archivos **que existen hoy**.
3. Arriba del plan, escribí estas secciones:
   - **Punto de partida: el código a mano**: una tabla con cada archivo existente y qué se le hace
     (🔍 se revisa, ✏️ se corrige, 🆕 nuevo, 🚫 no se toca) y por qué, en una línea.
     Nunca pongas 🗑️ borrar sin motivo escrito.
   - **Cómo queda la carpeta al final**: el árbol con cada archivo marcado igual y un comentario corto.
   - **Nombres que ya existen (NO cambiarlos)**: tabla archivo → nombre actual → qué es.
     Esta tabla es para **respetar** nombres, no para inventarlos.
   - **Qué pide la consigna y dónde se revisa**: tabla que une cada requisito `RN` de `SPEC.md`
     con el archivo y el paso donde se comprueba.
4. Partí el trabajo en **pasos chicos**: cada paso toca **un archivo o una función**. Entre 5 y 10 pasos.
5. Ordená los pasos de **adentro hacia afuera**: primero entorno y dependencias, después los datos
   (esquemas), después el prompt y el modelo, después la cadena, al final tests, README y repaso de comentarios.
   Lo que rompe (🔴) va antes que lo que solo mejora (🟡).
6. Para cada paso escribí:
   - un checkbox y un título: `- [ ] **Paso N · Título (archivo)**`;
   - su spec: `specs/spec-NN.md` (se escribe después, con `@spec-hallazgo N`);
   - **qué se revisa**, en 1 o 2 líneas simples;
   - **cómo verificarlo**: un comando copiable y lo que tiene que mostrar.
7. El **paso 1 siempre es la auditoría** (`@auditar` → `INFORME.md`), y el **último paso** siempre es el
   repaso de comentarios: leer solo los comentarios y ver si se entiende el flujo.
8. Arriba del todo, explicá en 2 líneas para qué sirve el plan: revisar de a un archivo por vez y no avanzar
   hasta que la verificación dé bien.
9. Al terminar, mostrá la lista de pasos y preguntá si está bien. El siguiente paso es `@spec-hallazgo 1`.
10. Sugerí el commit (no lo hagas vos): `git add SPEC.md PLAN.md` y
    `git commit -m "docs: spec y plan de revisión de la pre-entrega"`.
