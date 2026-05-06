# Определение ОС и запуск
OS=$(uname)
if [ "$OS" = "Darwin" ]; then
    sh run/MAC_OS_run_project.sh
elif [ "$OS" = "Linux" ]; then  
    bash run/LINUX_run_project.sh
else
    echo "Неизвестная ОС: $OS"
    exit 1
fi