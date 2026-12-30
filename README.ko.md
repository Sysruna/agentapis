# Sysruna / agentapis

AI 에이전트가 즉시 탐색·연동할 수 있는 ToS 검증 API, MCP 서버 및 x402 서비스 오픈 카탈로그(`CC0-1.0`)입니다.

[English README](./README.md) · [`llms.txt`](./llms.txt) · [`llms-full.txt`](./llms-full.txt) · [서비스 매니페스트](./manifest/sysruna-service.json) · [쇼케이스](https://www.sysruna.com/oss/agentapis?lang=ko)

## 핵심 기능
- 8개 YAML 카테고리에 걸친 108개 이상 ToS 검증 API/MCP/x402 엔트리
- 실시간 HTTP 및 x402 챌린지 헤더 헬스체크 프로브
- 주간 결정론적 분류 균형 및 중복 트리아지 워크플로우

## 빠른 시작
```bash
git clone https://github.com/Sysruna/agentapis.git
```

## 생태계 호환성 및 라이선스
- **독립 실행 우선**: 다른 모듈 없이 단독으로 설치·실행·검증할 수 있습니다.
- **공통 계약**: Draft 2020-12 JSON Schema(`v0.2.2` 바이트 잠금) 및 RFC 9457 Problem Details 준수.
- **MSA 오케스트레이션**: [`Sysruna/ereon`](https://github.com/Sysruna/ereon) 뒤에 표준 HTTP/MCP 인터페이스로 연결됩니다.
- **라이선스 및 기여**: `Apache-2.0` (`git commit -s` DCO 1.1 서명 필수). 보안 제보: [`SECURITY.md`](./SECURITY.md) / `space@sysruna.com`.
