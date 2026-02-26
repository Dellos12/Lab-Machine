#pragma once

#include "ofMain.h"
#include "ofxOsc.h"



// Definição da porta de escuta (deve ser a mesma no bridge.py)
#define PORTA_ESCUTA 12345


// Estrutura que define a inteligência de cada rolamento
struct AgenteFalha {
    glm::vec3 alvoPosicao;
    vector<glm::vec3> rastro;    // Memória do ciclo de dados
    float nivelDegradacao;
    vector<float> espectro;      // Bins da FFT
};



class ofApp : public ofBaseApp{

	public:
		void setup() override;
		void update() override;
		void draw() override;
		void exit() override;

		void keyPressed(int key) override;
		void keyReleased(int key) override;
		void mouseMoved(int x, int y ) override;
		void mouseDragged(int x, int y, int button) override;
		void mousePressed(int x, int y, int button) override;
		void mouseReleased(int x, int y, int button) override;
		void mouseScrolled(int x, int y, float scrollX, float scrollY) override;
		void mouseEntered(int x, int y) override;
		void mouseExited(int x, int y) override;
		void windowResized(int w, int h) override;
		void dragEvent(ofDragInfo dragInfo) override;
		void gotMessage(ofMessage msg) override;
		
        // OSC e Câmera
    ofxOscReceiver receptorOsc;
    ofEasyCam camera3D;

    // Geometria da Placa
    ofVboMesh malhaMembrana;
    int larguraGrade = 60;
    int alturaGrade = 60;
    vector<float> velocidadesVerticais;

    // --- VARIÁVEIS DE PROGNÓSTICO (ESTÁGIO 2) ---
    float rulGlobal = 9999.0;
    float tendenciaGlobal = 0.0;
    float anguloGlobal = 0.0;     // Recebe a deriva do Python
    string systemStatus = "AGUARDANDO SINAL";
    float constanteElasticidade; 
    // Contêiner de Agentes
    map<int, AgenteFalha> listaAgentes; 

};
