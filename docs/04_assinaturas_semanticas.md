
# 04. Assinaturas Semânticas: Traduzindo o Dado

**Conceito:** A "Voz da Máquina".
**Função:** Transformar o comportamento geométrico da **Placa Energizada** e os cálculos da **LSTM** em sentenças lógicas e diagnósticos industriais.

### 1. O Problema do "Dado Mudo"
Em sistemas comuns de telemetria, o desenvolvedor recebe apenas alertas de "Limite Excedido". No nosso estudo, criamos uma **Camada de Interpretação** que observa a trajetória do dado no manifold.

### 2. Os Estados de Conhecimento
Mapeamos quatro assinaturas principais com base no **Ângulo de Deriva** e no **Stress (Tendência)**:

*   **OPERAÇÃO_NOMINAL:** 
    - *Critério:* Stress baixo e trajetória centralizada.
    - *Semântica:* O "Circuito de Dados" está fechado e alinhado com as normas. O fluxo de energia é laminar.
*   **FASE_ANÔMALA:** 
    - *Critério:* Ângulo de deriva > 2.5 rad.
    - *Semântica:* O dado atingiu a borda do manifold seguro. A máquina mudou seu regime de operação de forma atípica.
*   **DERIVA_ACELERADA:** 
    - *Critério:* Stress (m) > 0.85 (Derivada positiva).
    - *Semântica:* A energia está subindo exponencialmente. A "Placa Energizada" começa a esquentar (Termografia Visual).
*   **RUPTURA_CRÍTICA:** 
    - *Critério:* RUL < 300 frames + Deformação Vertical > 500.
    - *Semântica:* Colapso topológico iminente. O circuito de dados "abriu" (rasgo na malha).

### 3. A Importância para o Gêmeo Digital
Ao registrar esses eventos no `semantic_signatures.log`, transformamos a telemetria em um **Log de Eventos Explicável (XAI)**. Isso permite que um operador entenda *por que* o sistema está em alerta, observando a "assinatura" deixada na membrana.

---
> **Conexão Técnica:** Utilizamos o [Python OSC Dispatcher](https://pypi.org) para capturar os picos de ressonância e rotulá-los em tempo real.
