#include "ofApp.h"

//--------------------------------------------------------------
void ofApp::setup(){
   // Configuração de ambiente e renderização
    ofSetBackgroundColor(0, 0, 15); // Azul profundo industrial
    ofEnableDepthTest();
    ofSetFrameRate(60);

    // Configura o receptor para as portas 12345 (Dados e Prognóstico)
    receptorOsc.setup(12345);

    // Inicialização da Malha (O Hiperplano de Referência)
    malhaMembrana.setMode(OF_PRIMITIVE_TRIANGLES);
    
    for (int y = 0; y < alturaGrade; y++) {
        for (int x = 0; x < larguraGrade; x++) {
            // Mapeia a grade para o espaço 3D (X, Z)
            float posicaoX = ofMap(x, 0, larguraGrade - 1, -800, 800);
            float posicaoZ = ofMap(y, 0, alturaGrade - 1, -800, 800);
            
            malhaMembrana.addVertex(glm::vec3(posicaoX, 0, posicaoZ));
            malhaMembrana.addColor(ofColor(0, 180, 255, 120));
            
            // Inicializa o vetor de velocidades verticais (Inércia nula)
            velocidadesVerticais.push_back(0.0f);
        }
    }

    // Define a topologia inicial conectando os triângulos
    for (int y = 0; y < alturaGrade - 1; y++) {
        for (int x = 0; x < larguraGrade - 1; x++) {
            int indiceAtual = x + y * larguraGrade;
            int proximoX = (x + 1) + y * larguraGrade;
            int proximoY = x + (y + 1) * larguraGrade;
            int diagonalXy = (x + 1) + (y + 1) * larguraGrade;

            malhaMembrana.addIndex(indiceAtual);
            malhaMembrana.addIndex(proximoX);
            malhaMembrana.addIndex(proximoY);

            malhaMembrana.addIndex(proximoX);
            malhaMembrana.addIndex(diagonalXy);
            malhaMembrana.addIndex(proximoY);
        }
    }  
  
}

//--------------------------------------------------------------
void ofApp::update(){
    // 1. INGESTÃO DE MENSAGENS OSC (ESTÁGIOS 1 E 2)
    while (receptorOsc.hasWaitingMessages()) {
        ofxOscMessage mensagem;
        receptorOsc.getNextMessage(mensagem);

        // Estágio 1: Recebe a Vibração e a Posição (FFT)
        if (mensagem.getAddress() == "/bearing/fft") {
            int id = mensagem.getArgAsInt(0);
            AgenteFalha &agente = listaAgentes[id];
            
            // Mapeia coordenadas do Manifold para o Hiperplano
            glm::vec3 novaPosicao = glm::vec3(ofMap(mensagem.getArgAsFloat(1), -15, 15, -700, 700), 
                                              0, 
                                              ofMap(mensagem.getArgAsFloat(2), -15, 15, -700, 700));
            
            // Cria o Ciclo de Dados (A Serpente)
            agente.rastro.push_back(novaPosicao);
            if (agente.rastro.size() > 15) {
                agente.rastro.erase(agente.rastro.begin());
            }
            
            agente.alvoPosicao = novaPosicao;
            agente.espectro.clear();
            for (size_t i = 3; i < (size_t)mensagem.getNumArgs(); i++) {
                agente.espectro.push_back(mensagem.getArgAsFloat(i));
            }
        }

        // Estágio 2: Recebe a Inteligência (Prognóstico)
        if (mensagem.getAddress() == "/bearing/prognosis") {
            rulGlobal = mensagem.getArgAsFloat(0);
            tendenciaGlobal = mensagem.getArgAsFloat(1);
            anguloGlobal = mensagem.getArgAsFloat(2);
        }
    }

    vector<glm::vec3> &vertices = malhaMembrana.getVertices();
    float tempoGlobal = ofGetElapsedTimef();

    // 2. FÍSICA DA PLACA (OPERADOR LAPLACIANO)
    for (int y = 1; y < alturaGrade - 1; y++) {
        for (int x = 1; x < larguraGrade - 1; x++) {
            int i = x + y * larguraGrade;
            
            float vizinhancaY = (vertices[i - 1].y + vertices[i + 1].y + 
                                 vertices[i - larguraGrade].y + vertices[i + larguraGrade].y) * 0.25f;
            
            float laplaciano = vizinhancaY - vertices[i].y;
            velocidadesVerticais[i] += laplaciano * constanteElasticidade;
            
            // O Amortecimento reage ao Prognóstico (Instabilidade)
            float fatorDamping = ofMap(rulGlobal, 500, 0, 0.93f, 0.98f, true);
            velocidadesVerticais[i] *= fatorDamping;
        }
    }

    // 3. INJEÇÃO DE ENERGIA PELO CICLO DE DADOS
    for (auto &par : listaAgentes) {
        AgenteFalha &a = par.second;
        if (a.espectro.empty()) continue;

        for (size_t j = 0; j < a.rastro.size(); j++) {
            glm::vec3 pontoRastro = a.rastro[j];
            float pesoCiclo = ofMap(j, 0, a.rastro.size(), 0.2f, 1.0f);

            for (size_t i = 0; i < vertices.size(); i++) {
                float distancia = glm::distance(glm::vec2(vertices[i].x, vertices[i].z), 
                                                glm::vec2(pontoRastro.x, pontoRastro.z));
                
                if (distancia < 140) {
                    float kernelEspacial = ofMap(distancia, 0, 140, 1.0f, 0.0f, true) * pesoCiclo;
                    
                    // Superposição Harmônica da FFT percorrendo o rastro
                    float somaEspectral = 0;
                    for (size_t b = 0; b < a.espectro.size(); b++) {
                        somaEspectral += sin(tempoGlobal * (b + 1) * 5.0f + j * 0.4f) * a.espectro[b];
                    }
                    velocidadesVerticais[i] += (somaEspectral * kernelEspacial * 0.025f);
                }
            }
        }
    }

    // 4. ATUALIZAÇÃO DA TOPOLOGIA E STATUS
    for (size_t i = 0; i < vertices.size(); i++) {
        vertices[i].y += velocidadesVerticais[i];
    }
    
    // Define a Assinatura Semântica baseada nos dados do Estágio 2
    if (rulGlobal < 300) systemStatus = "RUPTURA_CRITICA";
    else if (abs(tendenciaGlobal) > 0.85) systemStatus = "DERIVA_ACELERADA";
    else systemStatus = "OPERACAO_NOMINAL";
  
 
}

//--------------------------------------------------------------
void ofApp::draw(){
    camera3D.begin();
        ofRotateXDeg(25);
        
        // Desenha a Placa Energizada
        malhaMembrana.drawWireframe();

        // Desenha a Trajetória (Serpente) que percorre a placa
        for (auto &par : listaAgentes) {
            AgenteFalha &agente = par.second;
            for (size_t j = 0; j < agente.rastro.size(); j++) {
                float opacidade = ofMap(j, 0, agente.rastro.size(), 30, 255);
                ofSetColor(255, 255, 255, opacidade);
                ofDrawSphere(agente.rastro[j] + glm::vec3(0, -5, 0), 2);
            }
        }
    camera3D.end();

    // HUD DE INTELIGÊNCIA (PAINEL DE PROGNÓSTICO)
    ofDisableDepthTest();
    ofSetColor(0, 0, 0, 200);
    ofDrawRectangle(20, 20, 420, 150);
    
    ofSetColor(255);
    ofDrawBitmapString(">>> ANALISE SEMANTICA DE COLAPSO <<<", 40, 50);
    
    // Cor de Alerta baseada no RUL
    ofColor corIndicador = (rulGlobal < 400) ? ofColor::red : ofColor::cyan;
    ofSetColor(corIndicador);
    ofDrawBitmapString("ASSINATURA: " + systemStatus, 40, 75);
    
    ofSetColor(255);
    ofDrawBitmapString("RUL ESTIMADO: " + ofToString(rulGlobal, 0) + " FRAMES", 40, 95);
    ofDrawBitmapString("ANGULO DE DERIVA: " + ofToString(anguloGlobal, 2) + " RAD", 40, 115);
    ofDrawBitmapString("STRESS (TENDENCIA): " + ofToString(tendenciaGlobal, 4), 40, 135);
    
    ofEnableDepthTest();
}
//--------------------------------------------------------------
void ofApp::exit(){

}

//--------------------------------------------------------------
void ofApp::keyPressed(int key){

}

//--------------------------------------------------------------
void ofApp::keyReleased(int key){

}

//--------------------------------------------------------------
void ofApp::mouseMoved(int x, int y ){

}

//--------------------------------------------------------------
void ofApp::mouseDragged(int x, int y, int button){

}

//--------------------------------------------------------------
void ofApp::mousePressed(int x, int y, int button){

}

//--------------------------------------------------------------
void ofApp::mouseReleased(int x, int y, int button){

}

//--------------------------------------------------------------
void ofApp::mouseScrolled(int x, int y, float scrollX, float scrollY){

}

//--------------------------------------------------------------
void ofApp::mouseEntered(int x, int y){

}

//--------------------------------------------------------------
void ofApp::mouseExited(int x, int y){

}

//--------------------------------------------------------------
void ofApp::windowResized(int w, int h){

}

//--------------------------------------------------------------
void ofApp::gotMessage(ofMessage msg){

}

//--------------------------------------------------------------
void ofApp::dragEvent(ofDragInfo dragInfo){ 

}
