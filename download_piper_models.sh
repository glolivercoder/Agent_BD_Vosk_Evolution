#!/bin/bash
# Clona o repositório de vozes do Piper
echo "Baixando modelos de voz do Piper TTS..."
git clone https://huggingface.co/rhasspy/piper-voices
cd piper-voices

# Mova apenas os modelos de português (pt_BR) para o diretório do projeto
# Ajuste o caminho de destino conforme necessário
DEST_DIR="../models/piper"
mkdir -p $DEST_DIR

echo "Copiando modelos de voz em Português (pt_BR)..."
find . -name "*pt_BR*.onnx" -exec cp {} $DEST_DIR \;
find . -name "*pt_BR*.onnx.json" -exec cp {} $DEST_DIR \;

echo "Download e cópia concluídos."
cd ..
rm -rf piper-voices