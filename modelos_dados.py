# Saída estruturada sempre com um schema(pydantic) sempre que você precisar de números, recomendável usar saída estruturada

import streamlit as st
import tomllib
from pathlib import Path
from PIL import Image
from pydantic import BaseModel, Field
from google import genai
import io

# Configuração da página do Streamlit
st.set_page_config(
    page_title="NutriScan AI - Analisador Nutricional",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom premium CSS styling para o Streamlit
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Base Font Family */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* App header styling */
    .title-container {
        text-align: center;
        padding: 2rem 0;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.05) 100%);
        border-radius: 20px;
        border: 1px solid rgba(16, 185, 129, 0.15);
    }
    
    .title-main {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .title-sub {
        font-size: 1.1rem;
        color: #4B5563;
        font-weight: 400;
    }
    
    /* Card design */
    .premium-card {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 1.5rem;
        border: 1px solid #E5E7EB;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
    }
    .premium-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.02);
        border-color: #10B981;
    }
    
    /* Macro nutrients grid */
    .macro-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin: 1.5rem 0;
    }
    
    .macro-item {
        border-radius: 14px;
        padding: 1.2rem 0.8rem;
        text-align: center;
        font-weight: 600;
        transition: transform 0.2s;
    }
    .macro-item:hover {
        transform: scale(1.03);
    }
    
    .macro-cal {
        background: linear-gradient(135deg, #FEF2F2 0%, #FEE2E2 100%);
        border: 1px solid #FCA5A5;
        color: #DC2626;
    }
    .macro-carb {
        background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%);
        border: 1px solid #FCD34D;
        color: #D97706;
    }
    .macro-prot {
        background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
        border: 1px solid #93C5FD;
        color: #2563EB;
    }
    .macro-gord {
        background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
        border: 1px solid #6EE7B7;
        color: #059669;
    }
    
    .macro-value {
        font-size: 1.8rem;
        font-weight: 700;
        margin-bottom: 2px;
    }
    
    .macro-title {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        opacity: 0.85;
    }
    
    /* Badges list */
    .badge-flex {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 8px;
    }
    
    .pill-badge {
        padding: 6px 14px;
        border-radius: 50px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    .pill-yes {
        background-color: #D1FAE5;
        color: #065F46;
        border: 1px solid #A7F3D0;
    }
    .pill-no {
        background-color: #F3F4F6;
        color: #4B5563;
        border: 1px solid #E5E7EB;
    }
    
    .allergen-pill {
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FCA5A5;
    }
    
    .allergen-none {
        background-color: #F0FDF4;
        color: #166534;
        border: 1px solid #BBF7D0;
    }
    
    /* Health score gauge */
    .health-bar-container {
        margin: 1.5rem 0 0.5rem 0;
    }
    
    .health-bar-labels {
        display: flex;
        justify-content: space-between;
        font-size: 0.9rem;
        font-weight: 600;
        margin-bottom: 6px;
    }
    
    .health-bar-bg {
        background-color: #E5E7EB;
        border-radius: 8px;
        height: 12px;
        width: 100%;
        overflow: hidden;
    }
    
    .health-bar-fill {
        height: 100%;
        border-radius: 8px;
        transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .health-excellent {
        background: linear-gradient(90deg, #10B981 0%, #059669 100%);
    }
    .health-moderate {
        background: linear-gradient(90deg, #FBBF24 0%, #D97706 100%);
    }
    .health-poor {
        background: linear-gradient(90deg, #EF4444 0%, #DC2626 100%);
    }
    
    /* Upload custom styling */
    .uploaded-img-container {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid #E5E7EB;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        margin-top: 1rem;
    }
    
</style>
""", unsafe_allow_html=True)

MMODEL = 'gemini-3.1-flash-lite' #JAMAIS ALTERAR ESSE MODELO

class Pessoa(BaseModel):
    nome: str
    idade: str
    time_fav: str

# Mantemos a definição original como exemplo para o usuário
# jh_primata = Pessoa(nome="jh", idade="20", time_fav="corinthians")

class Refeicao(BaseModel):
    nome: str  = Field(description="Nome da refeição")  
    calorias: int = Field(description="Calorias da refeição")
    carboidrato: int = Field(description="Carboidrato da refeição")
    proteina: int = Field(description="Proteina da refeição")
    gordura: int = Field(description="Gordura da refeição")
    vegetariano: bool = Field(description="Vegetariano da refeição")
    vegano: bool = Field(description="Vegano da refeição")
    gluten_free: bool = Field(description="Gluten free da refeição")
    alergias: list = Field(description="Alergias da refeição")
    tipo_cozinha: str = Field(description="Tipo de cozinha da refeição")
    score_saude: int = Field(description="Score de saúde da refeição")
    nota_confianca: int = Field(description="Nota de confiança da refeição de 1 até 5.")


# --- Chamada à API Gemini ---
@st.cache_resource
def get_gemini_client():
    """Busca a chave da API e retorna o cliente GenAI."""
    api_key = None
    
    # 1. Tentar ler do segredo do Streamlit nativo (configurado via .streamlit/secrets.toml)
    if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
    else:
        # 2. Tentar buscar em caminhos relativos
        possible_paths = [
            Path(__file__).parent / ".streamlit" / "secrets.toml",
            Path(__file__).parent.parent / "analista_sonhos" / ".streamlit" / "secrets.toml"
        ]
        for p in possible_paths:
            if p.exists():
                try:
                    with open(p, "rb") as f:
                        secrets = tomllib.load(f)
                        if "GEMINI_API_KEY" in secrets:
                            api_key = secrets["GEMINI_API_KEY"]
                            break
                except Exception:
                    pass
                    
    if api_key:
        return genai.Client(api_key=api_key)
    return None


@st.cache_data(show_spinner=False)
def analisar_refeicao(image_bytes):
    """Envia a imagem para o Gemini com saída estruturada."""
    client = get_gemini_client()
    if not client:
        raise ValueError("Chave de API do Gemini não configurada.")
        
    img = Image.open(io.BytesIO(image_bytes))
    
    response = client.models.generate_content(
        model=MMODEL,
        contents=[img, "Extraia os dados nutricionais e informações desta refeição."],
        config=genai.types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Refeicao,
        ),
    )
    return response.parsed.model_dump()


# --- Renderização da Interface ---

st.markdown("""
<div class="title-container">
    <div class="title-main">🥗 NutriScan AI</div>
    <div class="title-sub">Envie a foto de um prato ou use a câmera e obtenha a análise nutricional estruturada instantaneamente</div>
</div>
""", unsafe_allow_html=True)

# Layout de duas colunas (Esquerda: Upload/Imagem, Direita: Resultados)
col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    st.markdown("### 📸 Captura / Envio do Prato")
    
    # Criar duas abas para seleção do input (Câmera ou Upload)
    tab_camera, tab_upload = st.tabs(["📷 Capturar da Câmera", "📁 Upload de Arquivo"])
    
    with tab_camera:
        camera_file = st.camera_input("Tire uma foto do seu prato")
        
    with tab_upload:
        uploaded_file = st.file_uploader(
            "Selecione uma imagem (JPG, PNG, WEBP)", 
            type=["jpg", "png", "webp", "jpeg"],
            help="Carregue a foto da sua refeição para analisar."
        )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Gerenciamento de Estado para a imagem ativa
    if "prev_camera_val" not in st.session_state:
        st.session_state.prev_camera_val = None
    if "prev_upload_val" not in st.session_state:
        st.session_state.prev_upload_val = None
    if "active_image" not in st.session_state:
        st.session_state.active_image = None
    if "image_source" not in st.session_state:
        st.session_state.image_source = None

    current_camera_val = camera_file.getvalue() if camera_file else None
    current_upload_val = uploaded_file.getvalue() if uploaded_file else None

    # Detecta se a câmera capturou uma nova imagem
    if current_camera_val != st.session_state.prev_camera_val:
        if current_camera_val is not None:
            st.session_state.active_image = current_camera_val
            st.session_state.image_source = "camera"
        elif st.session_state.image_source == "camera":
            st.session_state.active_image = None
            st.session_state.image_source = None
        st.session_state.prev_camera_val = current_camera_val

    # Detecta se foi feito upload de um novo arquivo
    if current_upload_val != st.session_state.prev_upload_val:
        if current_upload_val is not None:
            st.session_state.active_image = current_upload_val
            st.session_state.image_source = "upload"
        elif st.session_state.image_source == "upload":
            st.session_state.active_image = None
            st.session_state.image_source = None
        st.session_state.prev_upload_val = current_upload_val

    # Exibe a pré-visualização caso seja upload ou imagem de exemplo (a câmera já possui pré-visualização própria)
    if st.session_state.active_image is not None and st.session_state.image_source in ["upload", "example"]:
        st.markdown('<div class="uploaded-img-container">', unsafe_allow_html=True)
        st.image(st.session_state.active_image, use_container_width=True, caption="Imagem Selecionada")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Se nenhuma imagem foi capturada ou subida, exibe a de exemplo
    if st.session_state.active_image is None:
        default_img_path = Path(__file__).parent / "feijao-tropeiro-1.jpg"
        if default_img_path.exists():
            st.markdown("---")
            st.markdown("##### 💡 Exemplo de Teste")
            st.markdown('<div class="uploaded-img-container" style="max-height: 200px; overflow: hidden; margin-bottom: 10px;">', unsafe_allow_html=True)
            st.image(str(default_img_path), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
            if st.button("Analisar imagem de exemplo", type="secondary", use_container_width=True):
                with open(default_img_path, "rb") as f:
                    st.session_state.active_image = f.read()
                    st.session_state.image_source = "example"
                    st.rerun()
        else:
            st.info("💡 Envie uma imagem ou tire uma foto para começar a análise nutricional.")

    # Botão para resetar o estado da tela
    if st.session_state.active_image is not None:
        st.markdown(" ")
        if st.button("🔴 Limpar e Analisar Outro", type="primary", use_container_width=True):
            st.session_state.active_image = None
            st.session_state.image_source = None
            st.session_state.prev_camera_val = None
            st.session_state.prev_upload_val = None
            st.rerun()

# Lógica de análise e exibição de resultados
with col2:
    if st.session_state.active_image is not None:
        client = get_gemini_client()
        if not client:
            st.error("🔑 API Key do Gemini não encontrada! Verifique seu arquivo `.streamlit/secrets.toml`.")
        else:
            with st.spinner("🤖 O Gemini está escaneando e analisando os componentes do prato..."):
                try:
                    # Executa análise (usando cache para evitar re-chamadas desnecessárias)
                    refeicao_data = analisar_refeicao(st.session_state.active_image)
                    
                    # Exibe Nome e Cozinha
                    st.markdown(f'## 🍽️ {refeicao_data["nome"]}')
                    st.markdown(f'**🍳 Tipo de Cozinha:** {refeicao_data["tipo_cozinha"]}')
                    st.markdown('---')
                    
                    # Grade de Macronutrientes (exibição premium de metric)
                    st.markdown('### 📊 Macronutrientes')
                    st.markdown(f"""
                    <div class="macro-grid">
                        <div class="macro-item macro-cal">
                            <div class="macro-value">{refeicao_data["calorias"]}</div>
                            <div class="macro-title">Calorias (kcal)</div>
                        </div>
                        <div class="macro-item macro-prot">
                            <div class="macro-value">{refeicao_data["proteina"]}g</div>
                            <div class="macro-title">Proteínas</div>
                        </div>
                        <div class="macro-item macro-carb">
                            <div class="macro-value">{refeicao_data["carboidrato"]}g</div>
                            <div class="macro-title">Carboidratos</div>
                        </div>
                        <div class="macro-item macro-gord">
                            <div class="macro-value">{refeicao_data["gordura"]}g</div>
                            <div class="macro-title">Gorduras</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Perfil Alimentar (Vegetariano, Vegano, Gluten free)
                    st.markdown('### 🥗 Perfil Alimentar')
                    
                    veg_badge = '<div class="pill-badge pill-yes">🌿 Vegetariano</div>' if refeicao_data["vegetariano"] else '<div class="pill-badge pill-no">🥩 Não Vegetariano</div>'
                    vegan_badge = '<div class="pill-badge pill-yes">🌱 Vegano</div>' if refeicao_data["vegano"] else '<div class="pill-badge pill-no">🥚 Não Vegano</div>'
                    gluten_badge = '<div class="pill-badge pill-yes">🌾 Sem Glúten</div>' if refeicao_data["gluten_free"] else '<div class="pill-badge pill-no">🍞 Contém Glúten</div>'
                    
                    st.markdown(f"""
                    <div class="badge-flex">
                        {veg_badge}
                        {vegan_badge}
                        {gluten_badge}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Score de Saúde
                    score = refeicao_data["score_saude"]
                    # Suporta escala de 10 ou 100
                    max_score = 10 if score <= 10 else 100
                    percentage = (score / max_score) * 100
                    
                    if percentage >= 70:
                        score_class = "health-excellent"
                        score_desc = "Excelente 🌟"
                    elif percentage >= 40:
                        score_class = "health-moderate"
                        score_desc = "Moderado ⚠️"
                    else:
                        score_class = "health-poor"
                        score_desc = "Baixo 🚨"
                        
                    st.markdown(f"""
                    <div class="health-bar-container">
                        <div class="health-bar-labels">
                            <span><strong>Score de Saúde:</strong> {score}/{max_score}</span>
                            <span>{score_desc}</span>
                        </div>
                        <div class="health-bar-bg">
                            <div class="health-bar-fill {score_class}" style="width: {percentage}%;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.markdown('---')
                    
                    # Alergênicos
                    st.markdown('### ⚠️ Alergênicos')
                    alergias = refeicao_data.get("alergias", [])
                    # Remove vazios e faz limpeza
                    alergias = [a.strip() for a in alergias if a and a.strip()]
                    
                    if alergias:
                        allergens_badges = "".join([f'<div class="pill-badge allergen-pill">⚠️ {a}</div>' for a in alergias])
                        st.markdown(f'<div class="badge-flex">{allergens_badges}</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="pill-badge allergen-none">✅ Nenhum alergênico detectado</div>', unsafe_allow_html=True)
                        
                except Exception as e:
                    st.error(f"Erro ao analisar o prato: {str(e)}")
                    st.exception(e)
    else:
        st.markdown('<div style="text-align: center; color: #9CA3AF; padding: 4rem 0;">'
                    '<h3>Aguardando envio ou captura de imagem</h3>'
                    '<p>Use a câmera, faça upload de uma foto ou clique em "Analisar imagem de exemplo" para visualizar os dados.</p>'
                    '</div>', unsafe_allow_html=True)