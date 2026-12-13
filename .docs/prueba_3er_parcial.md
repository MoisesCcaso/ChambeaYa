# EVALUACIÓN PARCIAL 3 – PROYECTO FINAL – 2026-B

## INGENIERÍA DE SOFTWARE II

**Apellidos y Nombres:** ……………………………………………………………………

**Nombre del Proyecto:** ……………………………………………………………………

**Fecha:** 14 de diciembre del 2026  **Sección:** A

**Docente:** Edgar Sarmiento Calisaya

---

## LINEAMIENTOS

1. Formar equipos de trabajo de entre **3 a 6 integrantes**.
2. El objetivo del proyecto es construir (implementar o evolucionar) una aplicación web a través de un "pipeline de integración y despliegue continuo (CI/CD)", aplicando principios y prácticas de desarrollo de software, como **modularidad, automatización de pruebas y CI/CD**.
   - Evolucionar un proyecto web desarrollado en algún curso de Ingeniería de Software, Proyecto Interdisciplinar o Desarrollo Web.
   - Caso cambie de proyecto, considerar proyectos *Open Source* populares en GitHub.
3. Cada equipo debe:
   1. Evolucionar de forma colaborativa el código fuente de su proyecto vía un **Repositorio de Software (*GitHub*)**:
      1. **Crear ramas:** `master`, `desarrollo` [y para cada *feature* nueva o a ser evolucionada]: master → desarrollo → *feature*
      2. **Integrar los cambios (merge):** feature → desarrollo → master
      3. **Sincronizar los cambios (rebase o merge):** master → desarrollo [→ *feature*]

      > *Diagrama (Gitflow):* ramas MASTER, DEVELOP y dos FEATURE; las features se crean desde develop y se integran de vuelta a develop, que a su vez se integra a master.

   2. Planificar y hacer **seguimiento del proyecto** vía métodos de desarrollo ágiles – *Gestión de Tareas* – usando la herramienta **GitHub Project → Issues**:
      1. Crear etapas/flujo para seguimiento de tareas: **TO-DO, CURRENT, ITERATION, IN PROGRESS, FIX VALIDATION y DONE**.
      2. Adicionar tareas de implementación/evolución de los siguientes tipos (etiquetas):
         - **Nuevos Requisitos:** Historias de Usuario o tareas técnicas
         - **Mejoras:** refactorizaciones – *smells*
         - **Correcciones:** Bugs o vulnerabilidades o defectos
      3. Convertir tareas en issues para mantener la trazabilidad: cuando se completen las tareas, los commits deben estar vinculados a los issues → tareas.
4. Cada integrante debe participar en la implementación de por lo menos un módulo:
   - Número de commits de código fuente al repositorio principal en GitHub.
   - Número de tareas bajo su responsabilidad.
   - Definición de checklists para completar sus tareas.
5. Los equipos deben presentar semanalmente un avance del proyecto: se crearán tareas (prácticas y laboratorios) con los detalles correspondientes en el aula virtual para control.
   - La última presentación será sobre:
     - Proyecto: Propósito, Funcionalidades, Arquitectura y Tecnologías usadas.
     - Repositorio GitHub
     - Aplicación Web
     - Pipeline CI/CD
6. Preparar una **Presentación Previa (20/10/2026)**: descripción de 4 a 5 diapositivas sobre las características del proyecto seleccionado. La descripción debe abordar lo siguiente:
   - Proyecto: Propósito, funcionalidades y arquitectura.
   - Repositorio: GitHub
   - Plan: Distribución aproximada de los esfuerzos y tareas entre los miembros del equipo.
7. Después de la aprobación del tema del proyecto y algunas posibles modificaciones de este por parte del profesor, evolucionar el proyecto:
   - Automatizar pruebas funcionales y no funcionales,
   - Implementar el pipeline CI/CD
   - Ejecutar el pipeline CI/CD
   - Analizar los resultados

---

## ESPECIFICACIÓN DEL PROYECTO

Como Proyecto Final del curso, el equipo debe implementar un pipeline de CI/CD para desarrollar o evolucionar una aplicación web de software con las siguientes características:

- **Frontend:** HTML + JS + CSS, o cualquier biblioteca o framework basado en estos (por ejemplo, React).
- **Backend:** Java, C# o Python
  - **Framework Web MVC:** Spring (Java), ASP.NET MVC (C#) o Flask/Django (Python)
  - **Framework ORM:** JPA o Hibernate (Java), Entity Framework (C#) o SQLAlchemy (Python). En caso de MongoDB, usar un ODM ([ver bibliotecas](https://www.mongodb.com/developer/products/mongodb/mongodb-orms-odms-libraries)).
  - **Patrón de Arquitectura:** MVC + **Módulos** + (Capas o Microservicios o Eventos)
  - **Prácticas de desarrollo de software:**
    - *Domain-driven Design* (DDD) o *Clean Architecture*
    - Estilos y Convenciones de codificación
    - Codificación Limpia (*Clean Code*)
    - Principios SOLID
    - *Test-driven Development* (TDD)
- **Gestor de Base de Datos:** MySQL, PostgreSQL, MongoDB, Neo4J, *Firebase* u otro similar.

---

### Diagrama de arquitectura de referencia

> *Descripción del diagrama:*
>
> **Frontend – PRESENTACIÓN**
> - Cliente Rico (Mobile, SPA): Vistas UI, Componentes, Servicios
> - Cliente Web: Vistas UI (html, js, css)
> - Filters, Exception Handler, Controladores (MVC, REST, …)
>
> **Backend**
> - **SERVICIOS:** Interfaz Servicios, Servicios Impl., Adaptadores (DTOs)
> - **DOMINIO:** Fábricas, Servicios, Modelo (Entidades, VOs), Interfaz Repositorios
> - **REPOSITORIO:** Servicios Web, Servicios Externos, Persistencia (Config., ORM), Repositorios Impl.
> - Fuentes externas: Google, …; Firebase, …; RDBMS: MySQL
>
> **Transversales:** Monitoreo, Seguridad, Transacciones, Logging, Cache
>
> Leyenda: *Depende* (→), *Implementa* (→ con cabeza hueca), *Retorna* (⇢). Las excepciones se propagan hacia arriba entre capas.

---

## ENTREGABLES (18/12/2025)

- **Repositorio *GitHub*** del Proyecto, cuya documentación (*README*) debe explicar (con índice):
  - Nombre equipo de trabajo e integrantes
  - Propósito del proyecto
  - Funcionalidades: Alto Nivel (Diagrama de Casos de Uso UML) o Prototipo (o GUI)
  - Modelo de Dominio: Diagrama de Clases + Módulos
  - Visión General de Arquitectura: DDD [y Arquitectura Limpia] + Diagrama de Paquetes + Clases
  - Módulos y principales servicios REST disponibles: Formato Estándar *OpenAPI* y Herramienta *Swagger*:
    - Módulo: Nombre + \<Propósito\>
    - Operaciones disponibles (Método, URL y Parámetros)
    - Modelos: Entidades y Agregados o [Módulos] Clave
  - Etapas y tareas de pipeline CI/CD: Detalles de implementación e integración.
    - Construcción Automática
    - Análisis Estático
    - Pruebas Unitarias
    - Pruebas Funcionales
    - Pruebas de Seguridad
    - Pruebas de Performance
    - Gestión de Issues
    - Gestión de Entrega (Despliegue)
- **Gestión de Tareas** de implementación o evolución de solicitudes de cambio (requisitos, mejoras, correcciones) a través de un "*Kanban/Scrum Board*" en la herramienta ***GitHub Project***.
  - **Planificación de reléase:** GitHub Project → Issues → Commits → GitHub Release
- **Pipeline de CI/CD:** Para el Proyecto, implementar el esqueleto de un pipeline de CI/CD en ***Jenkins*** con las siguientes etapas y tareas:
  - a. **Construcción Automática:** Usar herramientas (por ejemplo, *Maven* o *Gradle* para Java)
  - b. **Análisis Estático de Código Fuente:** Usar herramienta *SonarQube*
  - c. **Pruebas Unitarias:** Usar frameworks *xUnit* (por ejemplo, *JUnit* para Java)
  - d. **Pruebas Funcionales:** Usar framework *Selenium* (o *Appium*, *SoapUI* o *Postman*)
  - e. **Pruebas de Performance:** Usar herramienta *JMeter*
  - f. **Pruebas de Seguridad:** Usar herramienta *OWASP ZAP*
  - g. Gestión de Issues: Usar *GitHub* Issues, *Trello* o *Jira*
  - h. Gestión de Entrega (Despliegue Automático): usar herramientas de containerización (*Docker*)

### Diagrama del pipeline CI/CD

> *Descripción del diagrama:*
>
> 1. El ingeniero de software (3–6 integrantes) hace commit/push del código fuente al repositorio (Git/GitHub).
> 2. Se dispara el pipeline CI/CD en Jenkins.
> 3. **Automatic Build:** Maven / Gradle.
> 4. **Code Quality Control:** SonarQube.
> 5. Medición de complejidad (grafo de flujo de control).
> 6. **Unit Testing:** JUnit, Mockito.
> 7. **Functional Testing:** Selenium WebDriver, SoapUI, Postman.
> 8. **Performance Testing:** Apache JMeter.
> 9. **Security Testing:** OWASP ZAP.
> 10. **Docker Image:** 10.1 se envía la imagen a un repositorio Nexus (versión/snapshot/release/artefacto); 10.2 se despliega la imagen Docker en el servidor web; 10.3 se envía notificación a Slack sobre todo el ciclo.
> 11. Si hay defecto (*yes*): se registra/rastrea el defecto/issue/tarea (Trello, GitHub) → 12. Refactor (SonarLint). Si no (*not*): se despliega.
>
> Actores: Product Owner y Team Leader/Scrum Master.

---

## EVALUACIÓN TÉCNICA DEL PROYECTO (Uso del Profesor)

### 1. Repositorio de Software (2 puntos)
- Sin repositorio – 0 pto
- Repositorio con rama única – 0 pto
- Repositorio con ramas master, desarrollo y features – 1 pto
- Repositorio con documentación (README) estructurada y consistente – 2 pto

### 2. Pipeline de CI/CD (2 puntos)
- Sin pipeline – 0 pto
- CI/CD por Jobs – 0 pto
- CI/CD por pipeline – 1 pto
- CI/CD por pipeline y disparado por eventos – commit en el repositorio del proyecto – 2 pto

### 3. Construcción automática (2 puntos)
- Sin construcción automática – 0 pto
- Solo por compilación – 0 pto
- Compilación y Gestión de Dependencias – 1 pto
- Compilación, Gestión de Dependencias y Empaquetado de la aplicación – 2 pto

### 4. Análisis estático de código fuente (2 puntos)
- Sin análisis – 0 pto
- Análisis estático en entorno local de desarrollo – IDE y SonarLint – 0 pto
- Análisis estático en entorno local de desarrollo – SonarQube – 1 pto
- Análisis estático con SonarQube e integrado con Jenkins – 2 pto

### 5. Pruebas Unitarias (2 puntos)
- Sin pruebas automatizadas – 0 pto
- Pruebas sin xUnit – 0 pto
- Pruebas con xUnit y mocking – 1 pto
- Pruebas con xUnit y mocking integrado con Jenkins – 2 pto

### 6. Pruebas Funcionales (2 puntos)
- Sin pruebas – 0 pto
- Pruebas sin automatización – 0 pto
- Pruebas automatizadas – 1 pto
- Pruebas automatizadas e integrado con Jenkins – 2 pto

### 7. Pruebas de API (2 puntos)
- Sin contratos – 0 pto
- Documenta todos los endpoints, métodos, parámetros, códigos de estado y esquemas – 0 pto
- Automatiza validaciones verificando códigos HTTP, tiempos de respuesta y valores de negocio – 1 pto
- Pruebas automatizadas e integrado con Jenkins – 2 pto

### 8. Pruebas de Rendimiento (2 puntos)
- Sin pruebas – 0 pto
- Pruebas sin automatización – 0 pto
- Pruebas automatizadas – 1 pto
- Pruebas automatizadas e integrado con Jenkins – 2 pto

### 9. Pruebas de Seguridad (2 puntos)
- Sin pruebas – 0 pto
- Pruebas sin automatización – 0 pto
- Pruebas automatizadas – 1 pto
- Pruebas automatizadas e integrado con Jenkins – 2 pto

### 10. Gestión de Cambios – Issues (1 punto)
- Sin gestión de cambios – 0 pto
- Gestión de cambios automatizado, pero sin seguimiento – 0 pto
- Gestión de cambios automatizado con seguimiento – 1 pto
- Gestión de cambios automatizado con seguimiento y notificación al equipo de desarrollo – 1 pto

### 11. Gestión de Entrega (2 puntos)
- Sin despliegue automático – 0 pto
- Despliegue automático por Construcción Automática – 0 pto
- Despliegue automático por CI/CD – 1 pto
- Despliegue automático por CI/CD y por "Container" – Docker – 2 pto
