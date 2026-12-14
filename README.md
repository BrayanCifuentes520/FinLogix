# FinLogix Austral · TI3062

Prototipo académico con datos ficticios. Trabaja desde la carpeta que contiene este README. Guarda capturas fuera del repositorio. No publiques sesiones, claves, tokens, archivos .env ni el contenido de Secrets Manager.

## 1. Ver la aplicación en Windows
Con Python 3.12 instalado, abre PowerShell en esta carpeta y ejecuta, línea por línea:

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r api\requirements.txt
    .\.venv\Scripts\python.exe -m unittest discover -s api -v
    .\.venv\Scripts\Activate.ps1
    .\local.ps1

Si tu equipo bloquea scripts, desde la carpeta raíz pega estas líneas en PowerShell en lugar de las dos últimas:

    $env:LOGIN_PASSWORD = [guid]::NewGuid().ToString("N")
    $env:SIGNING_KEY = [guid]::NewGuid().ToString("N")
    Write-Host $env:LOGIN_PASSWORD
    .\.venv\Scripts\python.exe local.py

Abre http://127.0.0.1:5000 con usuario demo y la clave temporal que aparece en tu terminal. Cierra con Ctrl+C y cierra la terminal. La simulación usa Flask para servir ambos componentes. AWS usa dos contenedores por nodo.

## 2. Preparar GitHub y el laboratorio
1. Crea un repositorio vacío, permite acceso al docente según la pauta. Desde esta carpeta, con Git instalado, reemplaza TU_USUARIO:

       git init -b main
       git add .
       git status
       git commit -m "Implementar FinLogix y controles de despliegue"
       git remote add origin https://github.com/TU_USUARIO/finlogix.git
       git push -u origin main

2. Revisa Actions → FinLogix. Cada push ejecuta validaciones. Solo Run workflow en main puede desplegar. Protege main y el entorno academy con revisión y restricción a main cuando estén disponibles. Verifica MFA del acceso institucional y de GitHub, registra cualquier limitación del laboratorio.
3. Inicia AWS Academy en us-east-1. Confirma saldo, permiso para crear CloudTrail, Secrets Manager, EC2, ALB, S3, CloudFormation y pasar un rol. Si la cuenta restringe IAM, confirma el nombre del perfil de instancia permitido, por ejemplo LabInstanceProfile. Un perfil amplio puede incumplir mínimo privilegio. Si hay denegaciones, guarda el evento exacto y solicita al docente el permiso o una alternativa aprobada. No desactives los controles.
4. En GitHub, Settings → Environments → academy, añade como **Environment secrets** los tres valores temporales de AWS Details / AWS CLI del laboratorio. Nombres exactos AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY y AWS_SESSION_TOKEN. Actualízalos al reiniciar el laboratorio. No me envíes los valores.
5. En ese entorno define la variable CLIENT_CIDR con tu IPv4 pública actual seguida de /32. No uses la IP privada de tu PC. Define INSTANCE_PROFILE solo si debes reutilizar un perfil. En blanco se crean rol y perfil dedicados.
6. Actions → FinLogix → Run workflow → main. Este paso consume créditos. El primer stack activa auditoría y guarda imágenes. El segundo crea la red y el servicio. Si falla, revisa Events del stack y el primer CREATE_FAILED. Si hay ROLLBACK_COMPLETE, corrige la causa antes de retirar el stack fallido del ejercicio y volver a ejecutar. El bucket se conserva y puede generar costos.
7. Guarda capturas de ambos CREATE_COMPLETE, checks verdes, grupos con 2 healthy y reglas de red. En Outputs de finlogix copia DNS. LoginSecretId identifica la clave de demo en Secrets Manager. Solo el responsable autorizado consulta su valor, fuera de grabaciones. Signing se reserva para la API. No uses contraseñas personales. El ALB de demostración usa HTTP limitado a tu IP, sin cifrado en tránsito. Para uso real incorpora HTTPS con certificado y dominio antes de transmitir datos sensibles.

## 3. Evidencias obligatorias
Desde el PC autorizado reemplaza el DNS:

    $base = "http://DNS-DEL-ALB"
    curl.exe -i "$base/health"
    curl.exe -i "$base/api/v1/liquidaciones"

Se esperan 200 y 401. Abre la raíz, inicia sesión y captura las dos filas y el estado 200 de liquidaciones en Red del navegador. Oculta Authorization, cuerpo de login y respuesta con token.

**P1.** Crea una rama de prueba desde main. El marcador es ficticio y corresponde a la regla del archivo .gitleaks.toml.

    git switch -c prueba-bloqueo
    ("FINLOGIX_TEST_" + "123456789012") | Set-Content -Encoding ascii prueba.txt
    git add prueba.txt
    git commit -m "Comprobar bloqueo de marcador ficticio"
    git push -u origin prueba-bloqueo
    git switch main

Captura el error de Gitleaks y el trabajo dependiente omitido. La rama también tiene restricción de despliegue. No fusiones su historial. Contrasta con la ejecución limpia de main.

**P2.** Con ambos nodos saludables, ejecuta lo siguiente y detén únicamente FinLogix-A de tu laboratorio durante la serie. Registra hora y estado del destino. Vuelve a iniciar A al terminar y confirma 2/2 en ambos grupos.

    1..90 | ForEach-Object {
      $t = Get-Date -Format HH:mm:ss
      try { $r = Invoke-RestMethod "$base/health" -TimeoutSec 3; "$t 200 $($r.node)" }
      catch { "$t ERROR $($_.Exception.Message)" }
      Start-Sleep 1
    } | Tee-Object continuidad.txt

Comprueba también el portal y la consulta autenticada durante la prueba. Si hay errores durante la detección, informa su número y duración. No asegures continuidad absoluta con una sola respuesta exitosa.

**P3.** En tu propio laboratorio, desde el mismo PC, prueba ambas IPv4 públicas actuales de tus EC2 y contrasta con el ALB operativo:

    Test-NetConnection IP-DE-NODO -Port 8000
    Test-NetConnection IP-DE-NODO -Port 8080

Espera TcpTestSucceeded False. En EC2 → Monitor and troubleshoot → Get system log revisa la prueba de lectura IAM ListRoles ejecutada al iniciar. Exige AccessDenied explícito y revisa CloudTrail en us-east-1. Un timeout no demuestra denegación IAM. Si se permite con el perfil institucional, registra la brecha. Nunca elimines recursos para probar permisos.

**P4.** CloudTrail → Event history en us-east-1. Filtra por Event name uno por uno CreateStack, GetSecretValue, StopInstances y StartInstances. Guarda hora, rol, recurso y resultado sin valores confidenciales. Comprueba también la entrega en el prefijo AWSLogs del bucket. Vincula cada captura con P1–P4 en el informe.

## 4. Cierre
Tras la revisión del docente y con autorización, retira primero finlogix y después finlogix-storage con CloudFormation. Conserva las evidencias exigidas. El bucket versionado tiene Retain y queda fuera de la eliminación automática. Revisa con tu docente su retención, versiones y costos. Retira las credenciales temporales del entorno GitHub.

## Anexo. Medir RNF-05 en PowerShell
Con $base definido y ambos nodos activos, mide el tiempo desde tu PC. Si falla alguna solicitud registra el error y repite con 30 respuestas válidas.

    $tiempos = 1..30 | ForEach-Object {
      (Measure-Command { Invoke-RestMethod "$base/health" -TimeoutSec 5 -ErrorAction Stop | Out-Null }).TotalMilliseconds
    }
    if ($tiempos.Count -eq 30) { "p95 en ms = " + ($tiempos | Sort-Object)[28] }

Para la entrega conserva de 8 a 12 páginas de cuerpo, Arial 11 o Calibri 11, interlineado sencillo. Inserta capturas legibles, ajusta saltos y revisa la URL en portada. Exporta como TI3062_U4_ES07_Informe_Apellido1_Apellido2_Apellido3.pdf con los apellidos que correspondan. Entrega exclusivamente en AAI hasta las 23:00 de la fecha agendada.
