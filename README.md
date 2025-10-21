# MVP Ciberseguridad Médica

## Descripción
Este proyecto es un **MVP (Producto Mínimo Viable)** de ciberseguridad médica desarrollado en **Python y Streamlit**.  
Permite subir datos simulados de pacientes, protegerlos con cifrado y detectar **anomalías** usando **IA (Isolation Forest)**.  
El objetivo es demostrar cómo se puede proteger la **PHI (Protected Health Information)** y monitorizar accesos en un entorno seguro.

## Funcionalidades
- Subida de archivos CSV con datos simulados.  
- Cifrado de datos sensibles usando **Fernet (cryptography)**.  
- Detección de anomalías en datos numéricos con **Isolation Forest (scikit-learn)**.  
- Visualización de resultados y alertas en un **dashboard de Streamlit**.  
- Registro de logs de acceso y eventos importantes (para trazabilidad).

## Tecnologías
- **Python 3.x**  
- **Streamlit**  
- **pandas**  
- **cryptography**  
- **scikit-learn**  
- **matplotlib / seaborn** (para gráficos opcionales)

## Instalación
1. Clonar el repositorio:
   ```bash
   git clone https://github.com/tuusuario/mvp-ciberseguridad-medica.git
   cd mvp-ci
:)
