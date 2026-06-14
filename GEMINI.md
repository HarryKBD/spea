# Project: Tri-Engine TTS System (Agent Mandates)

이 파일은 Gemini CLI 에이전트가 이 프로젝트의 구조를 이해하고, 다른 환경(클론한 새 컴퓨터 등)에서 작업을 즉시 재개할 수 있도록 돕는 지침서입니다.

## 1. 핵심 아키텍처 및 의존성

*   **엔진 구성:** XTTS v2, MeloTTS, GPT-SoVITS (Tri-Engine).
*   **GPT-SoVITS 연동:** 
    - 이 프로젝트는 `GPT_SoVITS_Repo/` 폴더 내의 공식 저장소 코드를 서브모듈처럼 사용하며, `api_v2.py`를 백그라운드 서버로 띄워 통신합니다.
    - **중요:** `.gitignore`에 의해 해당 폴더와 가중치가 제외되어 있으므로, 새로운 환경에서는 반드시 수동 클론과 가중치 다운로드가 필요합니다.
*   **참조 오디오:** `reference_audio/` 폴더의 `.wav` 샘플을 기반으로 목소리 복제를 수행합니다.

## 2. 새 환경에서의 복구 가이드 (에이전트 행동 지침)

다른 컴퓨터에서 이 프로젝트를 처음 열었을 때, 에이전트는 다음 순서로 환경을 점검하고 복구해야 합니다.

1.  **Python 환경:** 반드시 **Python 3.11**을 사용합니다. (3.12는 XTTS 의존성 이슈가 있음)
2.  **GPT-SoVITS 저장소 복구:**
    ```bash
    git clone https://github.com/RVC-Boss/GPT-SoVITS.git GPT_SoVITS_Repo
    ```
3.  **필수 가중치 경로 점검:** 다음 경로에 모델 파일이 존재하는지 확인하고, 없으면 `README.md`의 링크를 참조하여 다운로드해야 합니다.
    - `GPT_SoVITS_Repo/GPT_SoVITS/pretrained_models/gsv-v2final-pretrained/` (주 모델)
    - `GPT_SoVITS_Repo/GPT_SoVITS/pretrained_models/chinese-hubert-base/` (HuBERT)
    - `GPT_SoVITS_Repo/GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large/` (BERT)
4.  **샘플 오디오:** `reference_audio/`에 최소 하나 이상의 `.wav` 파일이 있어야 `main.py`가 정상 작동합니다.

## 3. 개발 및 수정 시 유의사항

*   **포트 사용:** GPT-SoVITS API는 기본적으로 `127.0.0.1:9880`을 사용합니다.
*   **자동 실행:** `main.py` 내의 `generate_gpt_sovits` 메서드는 서버가 꺼져 있을 경우 자동으로 실행하는 로직을 포함하고 있습니다. 서버 로그는 `GPT_SoVITS_Repo/api.log`에서 확인할 수 있습니다.
*   **의존성 관리:** `uv` 사용을 권장하며, `torch` 설치 시 반드시 `--extra-index-url https://download.pytorch.org/whl/cu121` 등을 통해 CUDA 가속 버전을 설치해야 성능이 보장됩니다.

## 4. 에이전트 협업 메모
이 프로젝트는 사용자가 3가지 엔진의 품질을 비교하는 데 목적이 있습니다. 새로운 기능을 추가할 때는 항상 세 엔진 모두에 영향이 가는지 확인하고, `-config` 메뉴를 통해 사용자가 직관적으로 설정을 제어할 수 있도록 유지하십시오.
