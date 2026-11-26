# TTAD Projects

## Clonar el proyecto

Para obtener una copia local del repositorio:

```bash
git clone https://github.com/wisaaco/TTAD_projects.git
cd TTAD_projects
```

## Si ya habías clonado el proyecto

Guarda tu trabajo local, actualiza la copia con el remoto y cambia a la rama `session2` para tener esos cambios:

```bash
cd TTAD_projects

git add -A
git commit -m "guardar cambios locales"

git fetch origin
git switch session2
```

Haz el commit solo si `git status` muestra cambios sin guardar. Si no hay nada que guardar, pasa directamente a `git fetch origin` y `git switch session2`.
