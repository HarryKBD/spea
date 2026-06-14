# Tri-Engine TTS System (XTTS v2, MeloTTS & GPT-SoVITS)

이 프로젝트는 로컬 환경에서 실행 가능한 최상급 품질의 한국어/영어 혼용 Text-to-Speech (TTS) 시스템입니다. 사용자의 요구사항에 맞춰 3가지 강력한 TTS 엔진을 통합하였으며, 한 번의 입력으로 각 엔진의 품질을 직접 비교해 볼 수 있습니다.

---

## 1. 주요 특징

*   **Tri-Engine 통합:**
    *   **GPT-SoVITS:** 로컬 TTS 중 최고 수준의 한국어 자연스러움과 문맥 인식 능력을 제공합니다.
    *   **XTTS v2:** 목소리 복제(Cloning) 기능이 뛰어나며 감정이 풍부한 음성을 생성합니다.
    *   **MeloTTS:** 생성 속도가 매우 빠르고 발음이 선명하여 전달력이 좋습니다.
*   **지능형 자동화:**
    *   GPT-SoVITS API 서버의 상태를 자동으로 감지하고 필요 시 백그라운드에서 자동 실행합니다.
    *   한국어와 영어가 섞인 문장을 분석하여 최적화된 언어 모델을 적용합니다.
*   **사용자 맞춤형 설정:** `-config` 옵션을 통해 엔진 선택, 목소리 샘플 변경, 속도 조절이 가능합니다.
*   **100% 로컬 실행:** 개인정보 보호 및 데이터 보안을 위해 모든 연산은 로컬 GPU에서 수행됩니다.

---

## 2. 설치 및 환경 설정

### 시스템 요구사항
*   **OS:** Linux (Ubuntu 권장)
*   **GPU:** NVIDIA GPU (RTX 3060 12GB 이상 권장, CUDA 지원 필수)
*   **Python:** 3.11 (호환성을 위해 3.11 사용)

### 환경 구축 방법
프로젝트 루트 디렉토리에서 다음 과정을 진행합니다.

1.  **가상환경 생성 및 활성화:**
    ```bash
    uv venv --python 3.11
    source .venv/bin/activate
    ```

2.  **의존성 설치:**
    이미 설치가 완료된 상태이지만, 재설치가 필요한 경우:
    ```bash
    uv pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu121
    uv pip install TTS unidic-lite mecab-python3 fugashi setuptools==69.5.1
    # MeloTTS 및 GPT-SoVITS 관련 패키지 설치
    uv pip install git+https://github.com/myshell-ai/MeloTTS.git
    cd GPT_SoVITS_Repo && uv pip install -r requirements.txt && cd ..
    ```

---

## 3. 사용 방법

가상환경이 활성화된 상태(`source .venv/bin/activate`)에서 실행합니다.

### 기본 텍스트 변환
한 문장 또는 여러 문장을 직접 입력하여 실행합니다.
```bash
python main.py "안녕하세요, 이 시스템은 3가지 엔진을 동시에 테스트합니다. Hello, world!"
```

### 텍스트 파일 변환
대량의 텍스트가 담긴 파일을 음성으로 변환합니다.
```bash
python main.py -f input.txt
```

### 설정 메뉴 사용 (`-config`)
대화형 메뉴를 통해 설정을 변경합니다.
```bash
python main.py -config
```
*   **1. 말투 및 감정 변경 (Tone/Emotion):** 
    - `reference_audio/` 폴더에 원하는 감정(기쁨, 슬픔, 차분함 등)이 담긴 5~10초 분량의 `.wav` 파일을 넣습니다.
    - `-config` 메뉴 1번에서 해당 파일을 선택하면, AI가 그 목소리의 톤과 감정을 학습하여 음성을 생성합니다.
*   **2. 속도 조절 (Global Speed):** 
    - 0.5x ~ 2.0x 사이의 숫자를 입력하여 엔진 전체의 말하기 속도를 조절합니다. (1.0이 기본값)
*   **3. 엔진 선택:** 
    - XTTS, MeloTTS, GPT-SoVITS 중 원하는 것만 골라 생성하거나 모두 생성할 수 있습니다.

---

## 4. 결과물 확인

모든 음성 파일은 `outputs/` 폴더에 생성됩니다.
*   `[시간]_gpt_sovits.wav`: 최고 품질의 한국어 음성
*   `[시간]_xtts.wav`: 자연스러운 감정형 음성
*   `[시간]_melo.wav`: 선명하고 빠른 음성

---

## 5. 참고 사항 및 팁

*   **GPT-SoVITS 초기화:** 이 엔진은 처음 호출될 때 서버를 띄우고 모델을 로드하는 데 약 20~30초가 소요됩니다. 서버가 한 번 실행되면 이후부터는 매우 빠르게 생성됩니다.
*   **GPU 메모리:** 3가지 엔진을 모두 로드할 경우 약 8~10GB의 VRAM을 사용합니다. 메모리가 부족할 경우 `-config` 메뉴에서 엔진을 하나씩 선택해 사용하세요.
*   **NLTK 데이터:** 최초 실행 시 언어 분석을 위한 NLTK 데이터가 자동으로 다운로드됩니다.
