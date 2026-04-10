# SCP Management MCP Server

Samsung Cloud Platform (SCP) Management API를 MCP 툴로 제공하는 서버입니다.  
AI 어시스턴트(Claude 등)가 SCP Management 서비스를 직접 조회할 수 있습니다.

## 제공 서비스

| 서비스 | 설명 |
|---|---|
| **Logging Audit** | 감사 로그 및 트레일 조회 |
| **Network Logging** | 네트워크 로깅 설정 및 스토리지 조회 |
| **Service Watch** | 대시보드, 로그 그룹, 알림, 이벤트 룰, 에이전트 다운로드 링크 조회 |
| **Cloud Monitoring** | 제품 유형, 메트릭, 주소록, 이벤트, 이벤트 정책 조회 |

## 설정

`.env.example`을 복사하여 `.env` 파일을 생성하고 인증 정보를 입력합니다.

```bash
cp .env.example .env
```

| 환경 변수 | 설명 | 기본값 |
|---|---|---|
| `SCP_ENVIRONMENT` | SCP 환경 (`e`, `s`, `g`) | `e` |
| `SCP_ACCESS_KEY` | SCP 액세스 키 | — |
| `SCP_ACCESS_SECRET_KEY` | SCP 시크릿 키 | — |
| `SCP_LANGUAGE` | 응답 언어 (`ko-KR`, `en-US`) | `ko-KR` |
| `SCP_SESSION_TOKEN` | 임시 자격 증명 세션 토큰 (선택) | — |

> SCP 콘솔 > API 인증키 관리에서 액세스 키와 시크릿 키를 발급받을 수 있습니다.

## Claude Code에 등록

```bash
claude mcp add --transport stdio scp-management -- uv --directory "C:\workspace\scp_mcp" run scp-management-mcp-server
```

등록 확인:

```bash
claude mcp list
```

## 직접 실행

```bash
uv run scp-management-mcp-server
```

## 개발

```bash
# 의존성 설치
uv sync --all-extras

# 전체 테스트 실행
uv run pytest

# 특정 서비스 테스트
uv run pytest tests/test_loggingaudit.py -v

# 린트
uv run ruff check .
```

## 아키텍처

```
src/scp_management_mcp/
├── server.py           # FastMCP 앱 진입점
├── client.py           # SCPClient (HMAC-SHA256 인증), SCPSettings
└── tools/
    ├── loggingaudit.py     # 4개 툴
    ├── network_logging.py  # 2개 툴
    ├── servicewatch.py     # 8개 툴
    └── cloudmonitoring.py  # 14개 툴
tests/                  # respx를 사용한 HTTP 목 테스트
```

## 인증 방식

SCP OpenAPI는 요청마다 HMAC-SHA256 서명을 사용합니다.

```
서명 = Base64( HmacSHA256( METHOD + encodeURI(URL) + timestamp + accessKey + "OpenApi", secretKey ) )
```

요청 헤더: `Scp-Accesskey`, `Scp-Signature`, `Scp-Timestamp`, `Scp-ClientType`, `Scp-Api-Version`

자세한 내용: [SCP API 인증 가이드](https://docs.e.samsungsdscloud.com/apireference/api-common/)
