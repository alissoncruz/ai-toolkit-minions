# Plano: auditar criptografia fraca

Data: 2026-12-11
Repositório: toolkit
Status: proposto

## Objetivo

O núcleo passa a apontar criptografia que já é fraca hoje e uso de chave pública quântico-vulnerável, e a indicar a API de substituição da linguagem do pack. A troca de algoritmo, de dado já gravado e de protocolo fica para quando a pessoa pedir.

## Fora de escopo

Não declara RSA com módulo de 2048 bits ou mais, OAEP na cifragem e PSS na assinatura como quebrado. Não trata RSA-3072 como defesa contra o algoritmo de Shor. Não migra cifra, hash de senha, token já emitido nem certificado. Não acrescenta biblioteca pós-quântica ao projeto. Não impõe prazo de agência federal americana. Não emite atestado FIPS 140. Não varre canal lateral, tempo de execução nem binário. Não duplica a regra de chave material do `secret-scan` e não imprime bytes de chave. Não instala workflow no projeto consumidor durante o sync. Não roda o sync noutro repositório. Não edita `features.log` nesta entrega de plano. Não cobre pack de camada (`maven`, `java-hexagonal`, `atende`).

## Módulos

Este repositório não tem `.cursor/minions.json`. A mudança é do núcleo, mais uma regra opcional nos cinco packs de linguagem.

Entram o motor `.cursor/hooks/crypto-audit.py`, a skill `crypto-audit` e o registro no `hooks.json`, ao lado dos ganchos atuais. `code`, `code-review` e `engineering.mdc` ganham um apontamento curto. `README.md`, `AGENTS.md`, `knowledge/INDEX.md`, `templates/AGENTS.project.md` e `packs/_template/README.md` descrevem a skill e o arquivo opcional do pack.

`scripts/minions_sync.py` passa a copiar `templates/crypto-audit.yml` para `.cursor/templates/` e, se o pack tiver, `crypto-rules.toml` para `.cursor/packs/<nome>/`. `scripts/test-crypto-audit.py` e `scripts/test-sync.sh` cobrem isso.

Os packs `java`, `kotlin`, `python`, `typescript` e `go` ganham `crypto-rules.toml`. Kotlin não passa a depender de `java`.

## Problema

RSA com módulo de 2048 bits ou mais, OAEP na cifragem e PSS na assinatura segue íntegro contra ataque clássico conhecido. O NIST SP 800-131A trata módulo abaixo de 2048 como fora do uso aprovado, e 2048 (112 bits clássicos) como aceitável. O que o código quebra hoje é configuração: chave curta, padding, hash, cifra de bloco antiga, modo, IV, gerador, hash de senha, TLS e JWT.

O que esses algoritmos perdem diante de um computador quântico criptograficamente relevante é o algoritmo de Shor. Isso vale para RSA, Diffie-Hellman de corpo finito, ECDH, ECDSA e EdDSA. Não existe hoje esse computador. O risco presente para confidencialidade é colher o tráfego ou o dado agora e decifrar depois (*harvest now, decrypt later*). Assinatura e autenticação não sofrem esse efeito retroativo: continuam válidas enquanto o algoritmo estiver íntegro no momento em que a autenticação ocorre. Os dois casos são quântico-vulneráveis. A urgência não é a mesma.

Subir o módulo RSA para 3072 aumenta a margem clássica (perto de 128 bits) para dado de vida longa. Não resiste ao Shor. A substituição quântica é outra primitiva.

Três padrões finais do NIST, aprovados em 13 de agosto de 2024:

| Padrão | Nome | Origem | Uso |
| --- | --- | --- | --- |
| FIPS 203 | ML-KEM | CRYSTALS-Kyber | Acordo de chave. Conjuntos ML-KEM-512, ML-KEM-768 e ML-KEM-1024. O IR 8547 recomenda ML-KEM-768 como padrão. |
| FIPS 204 | ML-DSA | CRYSTALS-Dilithium | Assinatura. Conjuntos ML-DSA-44, ML-DSA-65 e ML-DSA-87. |
| FIPS 205 | SLH-DSA | SPHINCS+ | Assinatura baseada em hash, sem estado. |

O FIPS 203 tem errata publicada pelo NIST. A skill cita o texto vigente na implementação e não congela constante tirada de memória.

O NIST IR 8547, final, de outubro de 2026, descreve a transição. Nas tabelas 2 e 4, RSA, ECDSA e EdDSA (assinatura) e Diffie-Hellman e MQV de corpo finito, ECDH e MQV, e RSA de estabelecimento de chave, todos com 112 bits clássicos ou mais, ficam *deprecated after 2030* e *disallowed after 2035* sob padrões e guias do NIST. *Deprecated*, no vocabulário do SP 800-131A que o relatório reproduz, significa que ainda pode ser usado, com risco, e o dono do dado decide. *Disallowed* significa que deixa de ser uso aprovado. A janela 2030–2035 não é uma proibição em 1º de janeiro de 2030.

O mesmo relatório registra prazos mais cedo para sistemas federais americanos de alto impacto (estabelecimento de chave até 31 de dezembro de 2030, assinatura até 31 de dezembro de 2031, TLS 1.3 até 2 de janeiro de 2030). Isso é política federal daquele país. Este toolkit não transforma esse calendário em bloqueio.

Cifra simétrica aprovada com 128 bits clássicos ou mais, inclusive AES-128, AES-192 e AES-256, o IR 8547 trata como categoria pós-quântica 1, 3 e 5. O aviso quântico não marca AES-GCM nem ChaCha20-Poly1305. SHA-1 já está depreciado para as aplicações que restam e fica *disallowed* em módulo FIPS depois de 2030. Isso é depreciação clássica, separada do Shor.

O grupo híbrido de TLS 1.3 `X25519MLKEM768` (ML-KEM-768 com X25519, ponto 4588 / `0x11EC`) está no RFC 10024, de agosto de 2026, junto com `SecP256r1MLKEM768` e `SecP384r1MLKEM1024`. O RFC 9954 é o quadro do híbrido: a sessão permanece segura enquanto um dos dois componentes resistir. O híbrido não torna pós-quântica a assinatura do certificado. O IR 8547 trata híbrido como passo de transição, com custo de complexidade, a caminho de um esquema só pós-quântico.

## O que o motor detecta

Cada regra tem `severity`: `block` ou `warn`. A coluna abaixo é a proposta. A pergunta 1 decide se `block` recusa a escrita ou se tudo vira aviso.

| Classe | Dispara | Gravidade proposta | Por quê |
| --- | --- | --- | --- |
| RSA menor que 2048 | Tamanho literal do módulo abaixo de 2048 | block | Abaixo do piso clássico do SP 800-131A. |
| RSA 2048 | Módulo literal 2048 | warn | Íntegro hoje. Para dado que precise continuar secreto por muitos anos, a skill recomenda 3072 ou mais, e lembra que isso não é defesa quântica. |
| PKCS #1 v1.5 na cifragem | Padding de cifragem v1.5, ou o nome que a linguagem dá a ele | block | Oráculo de padding (Bleichenbacher), não uma quebra do RSA. |
| RSA sem padding | Cifragem RSA determinística, sem OAEP | block | Sem segurança semântica. |
| PKCS #1 v1.5 na assinatura | Assinatura v1.5 com hash aprovado (SHA-256 ou mais) | warn | Ainda é uso comum. A substituição é PSS. Não é o mesmo defeito da cifragem. |
| MD5 e SHA-1 | Assinatura, hash de senha, ou digest nu de integridade | block | Colisão prática. SHA-1 em assinatura já está fora do SP 800-131A. |
| HMAC-SHA-1 | HMAC, não digest nu | warn | A colisão do SHA-1 não quebra o HMAC do mesmo jeito. Não bloquear TOTP legado. |
| MD5 ou SHA-1 fora de uso de segurança | `usedforsecurity=False` no hashlib, ou marcador de allow | passa | Checksum não criptográfico. |
| DES, 3DES, RC4, Blowfish | A cifra nomeada | block | Chave curta, fluxo quebrado ou bloco de 64 bits. |
| ECB | Modo ECB de cifra simétrica | block | Vaza padrão. A string JCA `RSA/ECB/OAEP...` não é modo ECB. |
| IV ou nonce literal | Vetor constante, inclusive só zeros, passado a cifra ou GCM | block | Nonce repetido em GCM permite recuperar a chave. |
| CBC sem MAC visível | CBC e nenhum HMAC no mesmo arquivo | warn | Oráculo de padding. CBC com HMAC no estilo cifrar-depois-autenticar não bloqueia. GCM ou ChaCha20-Poly1305 é a substituição. |
| Gerador inseguro | `Random` / `math/rand` / `Math.random` / `random` do Python cujo valor alimenta chave, IV, nonce, token ou senha na mesma expressão ou função | block | Só nesse uso. Sorteio de atraso ou de teste não dispara. |
| Hash rápido de senha | MD5, SHA-1, SHA-256 ou SHA-512 de variável de senha, sem KDF lento | block | Hash rápido não serve para senha. O nome que dispara é senha (`password`, `passwd`, `senha`), não todo `secret`. |
| KDF com parâmetro literal baixo | Abaixo do piso da seção Senha | warn | O custo está no código e dá para ver. |
| KDF com custo não literal | O número não aparece | warn | A skill pede o valor. Não inventa. |
| TLS anterior a 1.2 | SSLv3, TLS 1.0, TLS 1.1, ou o nome que a API dá a eles | block | Protocolo obsoleto. TLS 1.2 não é defeito. |
| Verificação de certificado desligada | Trust-all, `InsecureSkipVerify`, `CERT_NONE`, `rejectUnauthorized: false`, verificador de nome que aceita tudo | block | Aceita qualquer servidor. |
| DH menor que 2048 | Grupo literal abaixo de 2048 bits | block | Logjam e piso do SP 800-131A. |
| Curva pequena | Corpo abaixo de 224 bits (`secp112r1`, `secp128r1`, `secp160*`, `secp192*`, `prime192v1`, `sect163*`) | block | Abaixo de 112 bits clássicos. |
| P-224 | Curva de 224 bits | warn | 112 bits clássicos, dentro da janela do IR 8547, folga pequena. |
| JWT `alg` none ou verificação desligada | `none`, `UnsafeAllowNoneSignatureType`, `verify_signature: false` | block | Assinatura ignorada. |
| JWT HMAC com segredo literal curto | HS256, HS384 ou HS512 com string literal de menos de 32 bytes | block | O RFC 7518 pede chave pelo menos do tamanho da saída do hash. |
| JWT sem algoritmo fixado na verificação | `decode` sem lista de algoritmos | warn | Confusão de algoritmo. A skill olha; o regex não prova o ataque. |
| Chave no código | PEM, `PRIVATE KEY`, segredo de alta entropia | não é regra daqui | O `secret-scan` já recusa, omite o valor e pede a rotação. |
| RSA, DH, ECDH, ECDSA, EdDSA | Uso da primitiva, mesmo com tamanho aceitável | warn, `quantum = "vulnerable"` | Inventário. Nunca `block`. |

AES-GCM, ChaCha20-Poly1305, SHA-256, SHA-384 e SHA-512 não entram no inventário quântico.

## Senha

Piso copiado na implementação, com a data da leitura gravada na skill. Se a página mudar, o teste que trava o inteiro é o que quebra, e a pessoa decide se atualiza.

Do OWASP Password Storage Cheat Sheet: Argon2id em qualquer linha equivalente (19 MiB e t=2 e p=1, ou 46 MiB e t=1 e p=1, ou 12 MiB e t=3 e p=1, ou as linhas seguintes da mesma página); scrypt com N=2^17, r=8 e p=1; bcrypt com custo 10 ou mais, lembrando o limite de 72 bytes da entrada; PBKDF2-HMAC-SHA-256 com 600 000 iterações ou mais.

Do OWASP ASVS 5.0, apêndice C: PBKDF2-HMAC-SHA-512 com 210 000 iterações ou mais. Para Argon2, scrypt, bcrypt e PBKDF2-SHA-256, a cheat sheet ganha se os dois textos divergirem.

Sal ausente ou sal literal na senha é `block` quando aparece no código. A skill não acrescenta pacote. Usa a biblioteca que o projeto já tem. Se não houver nenhuma, indica PBKDF2 da biblioteca padrão da linguagem, ou o módulo já usual dela, e pergunta antes de adicionar dependência.

## Padrões por pack

A regra mora em `crypto-rules.toml` do pack. O id leva o prefixo da linguagem. O campo `replacement` é a frase que o gancho e a skill mostram. Regex exato fica para a implementação; o contrato é a API abaixo. Arquivo fora do glob do pack não é avaliado por aquela regra. Markdown, plano e a própria skill não passam pelo motor.

Kotlin repete o conjunto JVM do Java com id próprio e acrescenta o que é só dele. Um teste falha se uma regra JVM do Java não tiver par no Kotlin. Os packs não compartilham arquivo, porque `kotlin` não exige `java`.

### Java (`.java`)

| Achado | Padrão | Substituição |
| --- | --- | --- |
| RSA curto | `KeyPairGenerator.getInstance("RSA")` com `initialize(n)` ou `RSAKeyGenParameterSpec` e n literal | `initialize(3072)` ou mais para dado de vida longa. 2048 é aviso, não bloqueio. |
| PKCS #1 v1.5 | `Cipher.getInstance("RSA/ECB/PKCS1Padding")` ou `RSA/None/PKCS1Padding` | `Cipher.getInstance("RSA/ECB/OAEPWithSHA-256AndMGF1Padding")` com `OAEPParameterSpec("SHA-256", "MGF1", MGF1ParameterSpec.SHA256, PSpecified.DEFAULT)`. O trecho `ECB` nessa string é exigência do JCA, não modo ECB. |
| Sem padding | `RSA/ECB/NoPadding`, `RSA/None/NoPadding` | OAEP, como acima. `Cipher.getInstance("RSA")` cai aqui. `Signature.getInstance("RSA")` não cai. |
| Hash de assinatura | `MD5withRSA`, `SHA1withRSA`, `SHA1withECDSA` | `SHA256withRSA` ou `Signature.getInstance("RSASSA-PSS")` com `PSSParameterSpec`. Curva: `SHA256withECDSA`, com o aviso quântico à parte. |
| Digest | `MessageDigest.getInstance("MD5")`, `"SHA-1"` ou `"SHA1"` | `SHA-256` para integridade. Senha segue a regra de senha. |
| DES, 3DES, RC4, Blowfish | `DES`, `DESede`, `RC4`, `ARCFOUR`, `ARC4`, `Blowfish` no `Cipher` | `AES/GCM/NoPadding`, IV de 12 bytes vindo de `SecureRandom`, tag de 128 bits. |
| ECB | `AES/ECB` e afins | GCM. Não disparar em `RSA/ECB/OAEP...`. |
| IV estático | `IvParameterSpec` com array literal, ou `new byte[n]` usado como IV sem `nextBytes` | `SecureRandom.nextBytes` num array de 12 bytes, antes do GCM. |
| CBC | `AES/CBC/PKCS5Padding` sem `Mac` no arquivo | `AES/GCM/NoPadding`. |
| Gerador | `java.util.Random`, `Math.random`, `ThreadLocalRandom` alimentando chave, IV ou token | `java.security.SecureRandom`. |
| Senha | `MessageDigest` de senha; no Spring, `NoOpPasswordEncoder`, `MessageDigestPasswordEncoder`, `StandardPasswordEncoder`, `Md4PasswordEncoder`, `LdapShaPasswordEncoder` | Se o projeto já tem Spring Security, `Argon2PasswordEncoder` ou `BCryptPasswordEncoder` com força 10 ou mais. Sem isso, `SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256")` no piso da seção Senha. Argon2 do Bouncy Castle só se essa biblioteca já estiver no classpath. |
| TLS | `SSLContext.getInstance` com `SSL`, `SSLv3`, `TLSv1` ou `TLSv1.1` | `TLSv1.2` no mínimo. `TLSv1.3` é preferência, não bloqueio. O literal `"TLS"` é aviso: o conjunto habilitado depende do JDK. |
| Certificado | `X509TrustManager` com verificação vazia, `HostnameVerifier` que devolve true | Trust store padrão. Não instalar um que aceita tudo. |
| DH e curva | `DHParameterSpec` ou `initialize` de DH abaixo de 2048; `ECGenParameterSpec` com curva da tabela | Não montar DH à mão. Se ficar, grupo de 2048 ou mais. Curva: `secp256r1`. X25519 para acordo. O aviso quântico permanece. |
| JWT | `SignatureAlgorithm.NONE`; algoritmo `none` do Auth0; parser sem algoritmo exigido | Fixar um algoritmo. Segredo HMAC vem de variável de ambiente, com 32 bytes ou mais. Material no código é caso do `secret-scan`. |
| Inventário | `KeyPairGenerator` `RSA`, `EC` ou `DiffieHellman`; `Signature` RSA, ECDSA ou EdDSA | Não adicionar Bouncy Castle por causa disto. Se já houver, a skill aponta ML-KEM e ML-DSA do pacote PQC dessa versão. No JSSE, JDK 25.0.5+ e JDK 27 (JEP 527) já negociam `X25519MLKEM768`. Não reduzir `jdk.tls.namedGroups` a uma lista só clássica. |

### Kotlin (`.kt`, `.kts`)

As linhas JVM acima valem com os mesmos nomes de API. A mais:

| Achado | Padrão | Substituição |
| --- | --- | --- |
| Gerador | `kotlin.random.Random` alimentando chave, IV ou token | `java.security.SecureRandom`. |
| TLS do Ktor | Cliente ou servidor com `TrustManager` que aceita qualquer certificado, ou contexto TLS 1.0 ou 1.1 | Contexto padrão, TLS 1.2 ou 1.3, verificação de nome ligada. |

### Python (`.py`)

| Achado | Padrão | Substituição |
| --- | --- | --- |
| RSA curto | `generate_private_key(..., key_size=n)` do `cryptography`; `RSA.generate(n)` do PyCryptodome | `key_size` 3072 para dado de vida longa. 2048 é aviso. |
| PKCS #1 v1.5 | `PKCS1_v1_5` na cifragem; `padding.PKCS1v15()` junto de `encrypt` | `padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)`. No PyCryptodome, `PKCS1_OAEP.new` com SHA-256. `PKCS1v15` junto de `sign` é aviso (preferir PSS). Se o motor só vir o nome, a gravidade é warn e a skill distingue a cifragem. |
| Hash | `hashes.MD5()`, `hashes.SHA1()`, `hashlib.md5()`, `hashlib.sha1()` | `hashes.SHA256()` ou `hashlib.sha256()`. `usedforsecurity=False` passa. |
| Cifras velhas | `TripleDES`, `DES`, `DES3`, `ARC4`, `Blowfish` | `algorithms.AES` com `modes.GCM`, nonce de `os.urandom(12)`. |
| ECB e CBC | `modes.ECB()`, `MODE_ECB`; `modes.CBC()`, `MODE_CBC` | `modes.GCM`. CBC sem HMAC visível é aviso. |
| IV literal | `iv=` com bytes constantes | `os.urandom(12)` no GCM. |
| Gerador | `random.randbytes`, `random.randint`, `random.choice` para token ou chave | `secrets.token_bytes` ou `secrets.token_urlsafe`. |
| Senha | `hashlib` rápido de senha | `argon2.PasswordHasher` se `argon2-cffi` já for dependência; senão `hashlib.scrypt` ou `hashlib.pbkdf2_hmac("sha256", ...)` no piso. `bcrypt` só se o pacote já existir. Não dar `pip install` sem perguntar. |
| TLS | `PROTOCOL_TLSv1`, `PROTOCOL_TLSv1_1`, `PROTOCOL_SSLv3`; `_create_unverified_context`; `CERT_NONE`; `check_hostname = False` | `ssl.create_default_context()`. |
| DH e curva | `generate_parameters(..., key_size=1024)`; `SECP192R1`, `SECT163K1` e as curvas da tabela | Grupo de 2048 ou mais só se o DH precisar ficar. Curva: `SECP256R1` ou `X25519`. |
| JWT | PyJWT ou python-jose com `algorithms` contendo `none`, ou `verify_signature` falso | Lista com um algoritmo, `RS256` ou HMAC com segredo longo vindo do ambiente. |
| Inventário | `rsa`, `ecdh`, `ecdsa`, `ed25519` do `cryptography` ou do PyCryptodome | Não instalar `liboqs`. O `ssl` usa o OpenSSL ligado ao interpretador. OpenSSL 3.5 ou mais oferece `X25519MLKEM768` por padrão. A skill manda ler `ssl.OPENSSL_VERSION`. |

### TypeScript e JavaScript (`.ts`, `.tsx`, `.js`, `.jsx`, `.mjs`, `.cjs`)

O pack `typescript` já cobre os dois.

| Achado | Padrão | Substituição |
| --- | --- | --- |
| RSA curto | `generateKeyPair` `"rsa"` com `modulusLength` literal abaixo de 2048 | 3072 para dado de vida longa. 2048 é aviso. |
| PKCS #1 v1.5 | `RSA_PKCS1_PADDING` em `publicEncrypt` ou `privateDecrypt` | `RSA_PKCS1_OAEP_PADDING` com `oaepHash: "sha256"`. |
| Sem padding | `RSA_NO_PADDING` | OAEP, como acima. |
| Hash | `createHash("md5")`, `createHash("sha1")` | `createHash("sha256")` para integridade. |
| Cifra | `createCipher`; `createCipheriv` com `des`, `des-ede3`, `rc4`, `bf`, `blowfish` ou `aes-*-ecb` | `aes-256-gcm` e `crypto.randomBytes(12)`. `createCipher` deriva IV de senha e fica no bloqueio. |
| CBC | `aes-256-cbc` e afins | GCM. Sem HMAC visível, aviso. |
| Gerador | `Math.random` para token ou chave | `crypto.randomBytes` ou `crypto.randomInt`. |
| Senha | `createHash(...).update(password)` | `bcrypt` ou `argon2` se o `package.json` já tiver o pacote. Senão `crypto.scrypt` ou `crypto.pbkdf2` no piso. Não acrescentar pacote npm sem perguntar. |
| TLS | `minVersion` `TLSv1` ou `TLSv1.1`; `secureProtocol` de TLS 1.0 ou 1.1; `rejectUnauthorized: false` | `minVersion: "TLSv1.2"`, verificação ligada. Não apontar `ecdhCurve` só para curvas clássicas quando o Node embute OpenSSL 3.5 (Node 22.20 ou mais, e 24.5 ou mais): isso tira o `X25519MLKEM768`. |
| DH e curva | `createDiffieHellman` com primo menor que 2048; `createECDH("secp192k1")`, `prime192v1` | Não montar DH à mão. Curva: `prime256v1`, ou `generateKeyPair("x25519")`. |
| JWT | `jsonwebtoken` com `algorithm: "none"` ou `algorithms` contendo `none`; `jwt.decode` usado como se verificasse | Se `jose` já estiver no projeto, usar `jose`. Senão, `jsonwebtoken` com `algorithms: ["RS256"]` fixo. HMAC com segredo de ambiente, 32 bytes ou mais. |
| Inventário | `rsa`, `ec`, `dsa` em `generateKeyPair` ou em JWT assimétrico | Não instalar pacote pós-quântico. A skill lê `process.versions.openssl`. |

### Go (`.go`)

| Achado | Padrão | Substituição |
| --- | --- | --- |
| RSA curto | `rsa.GenerateKey(rand.Reader, n)` com n literal abaixo de 2048 | 3072 para dado de vida longa. 2048 é aviso. |
| PKCS #1 v1.5 | `rsa.EncryptPKCS1v15`, `rsa.DecryptPKCS1v15` | `rsa.EncryptOAEP(sha256.New(), rand.Reader, pub, msg, nil)`. |
| Assinatura | `rsa.SignPKCS1v15` com `crypto.MD5` ou `crypto.SHA1`; ECDSA com SHA-1 | `rsa.SignPSS` com SHA-256 e `PSSSaltLengthEqualsHash`. PKCS #1 v1.5 com SHA-256 é aviso. |
| DES, 3DES, RC4 | `des.NewCipher`, `des.NewTripleDESCipher`, `rc4.NewCipher` | `aes.NewCipher` e `cipher.NewGCM`. |
| Blowfish | `golang.org/x/crypto/blowfish` | GCM. |
| ECB | `block.Encrypt` em laço, sem `NewGCM`, `NewCBCEncrypter` nem `NewCTR` no arquivo | Aviso. O padrão é frouxo de propósito, para não marcar o miolo de um modo já pronto. |
| CBC | `cipher.NewCBCEncrypter` ou `NewCBCDecrypter` | `cipher.NewGCM`. Aviso. |
| Nonce | Slice literal ou `make` passado ao modo sem `crypto/rand` | `io.ReadFull(rand.Reader, nonce)` com 12 bytes no GCM. O import é `crypto/rand`. |
| Gerador | `math/rand` ou `math/rand/v2` alimentando chave, token ou nonce | `crypto/rand`. |
| Senha | `sha256.Sum256` ou `md5.Sum` de senha | `golang.org/x/crypto/bcrypt` com custo 10 ou mais, `argon2.IDKey` ou `scrypt.Key`, se o módulo já estiver no `go.mod`. A biblioteca padrão não tem bcrypt. Acrescentar módulo pede confirmação. |
| TLS | `MinVersion` `VersionSSL30`, `VersionTLS10` ou `VersionTLS11`; `InsecureSkipVerify: true` | `MinVersion: tls.VersionTLS12`. |
| DSA e curva | `crypto/dsa`; `elliptic.P224` | Não usar DSA. P-224 é aviso. P-256 é só inventário quântico. |
| JWT | `jwt.UnsafeAllowNoneSignatureType`, `SigningMethodNone`; `Parse` cujo callback não recusa método inesperado | `github.com/golang-jwt/jwt/v5` com função de chave que aceita um método só. |
| Inventário | `rsa`, `ecdsa`, `ecdh`, `elliptic` | Desde o Go 1.24, `crypto/tls` inclui `X25519MLKEM768` no padrão. `CurvePreferences` só com curvas clássicas, ou `GODEBUG=tlsmlkem=0`, é aviso quântico. `crypto/mlkem` entra na frase de substituição quando o `go` que o `go.mod` pede documenta esse pacote. Assinatura ML-DSA na biblioteca padrão só é recomendada quando essa versão documenta o pacote como público. Até lá o aviso de ECDSA fica sem patch. Não acrescentar módulo pós-quântico de terceiro. |

## Prontidão pós-quântica

O CLI ganha `--inventory`. Cada linha JSON tem arquivo, linha, família (`rsa`, `ffdh`, `ecdh`, `ecdsa`, `eddsa`), primitiva (`key-establishment` ou `signature`), `severity: warn` e `quantum: vulnerable`. AES-GCM e hash aprovado saem com `quantum: not-applicable` só se a pessoa passar `--inventory --all`. O padrão lista apenas o que é quântico-vulnerável.

A mensagem distingue os dois casos. Estabelecimento de chave e cifra carregam colher-agora-decifrar-depois. Assinatura continua íntegra até existir computador quântico capaz de quebrá-la; a migração segue a janela do IR 8547, *deprecated after 2030* e *disallowed after 2035*.

Onde a biblioteca do projeto já negocia híbrido, a skill aponta isso e não vende pacote novo:

| Stack | O que olhar | Híbrido já disponível |
| --- | --- | --- |
| Go `crypto/tls` | `CurvePreferences` e `GODEBUG=tlsmlkem` | `X25519MLKEM768` no padrão desde o Go 1.24. |
| Java JSSE | `jdk.tls.namedGroups` | JDK 25.0.5+ e JDK 27 (JEP 527), no padrão. |
| Bouncy Castle, se já estiver no classpath | BCJSSE | `X25519MLKEM768` oferecido primeiro por padrão desde a 1.87. A skill lê a versão do projeto antes de cravar o número. |
| Node | `process.versions.openssl` | OpenSSL 3.5 embutido (Node 22.20+ e 24.5+), no padrão, se `ecdhCurve` não tiver sido reduzido. |
| Python `ssl` | `ssl.OPENSSL_VERSION` | O híbrido aparece quando o interpretador está ligado a OpenSSL 3.5 ou mais. Não é propriedade da versão do Python sozinha. |

Híbrido de TLS protege o acordo de chave da sessão. A assinatura do certificado continua clássica. A skill diz as duas coisas. HQC foi escolhido pelo NIST para padronização futura e ainda não é FIPS. A skill não o recomenda.

CycloneDX CBOM não entra nesta entrega. O JSON do `--inventory` é o relatório. Um arquivo CBOM seria mapeamento desse JSON noutro plano, sem um segundo scanner.

Se a pergunta 3 ficar para outro plano, esta seção inteira sai da implementação. As regras `block` e `warn` clássicas permanecem.

## Mecanismos

Quatro propostas. Nenhuma sozinha cobre agente, commit feito fora do Cursor e revisão.

| Mecanismo | O que faz | Custo | Proposta |
| --- | --- | --- | --- |
| Skill `crypto-audit` | Procedimento de revisão e a frase de substituição. Vale quando o gancho não rodou. | Depende de o agente abrir a skill. | Entra. É o núcleo da entrega. |
| Gancho `preToolUse` | Na escrita, recusa o que for `block` ou só avisa, conforme a pergunta 1. `warn` devolve `permission: allow` e `agent_message`. | `failClosed: true` trava toda escrita se o script quebrar. Falso positivo de regex trava o agente se a gravidade for `block`. | Entra. Sem gancho de `git commit` nem de `git push`: o `secret-scan` continua dono desse portão. Commit feito fora do agente fica para o CI, quando a pessoa ligar. |
| CI com o mesmo script | `python3 .cursor/hooks/crypto-audit.py --range` no pull request. Sem Semgrep e sem rede. | Regex erra onde um AST acertaria. Semgrep reduziria alguns falsos positivos e traria outro binário, regras de terceiros que não seguem esta tabela, e um gancho local que deixaria de ser só Python. O gancho do `secret-scan` evitou binário por isso. | Template em `templates/crypto-audit.yml`, copiado para `.cursor/templates/`. Não vai para `.github/workflows/` do destino. A pergunta 2 decide se este toolkit liga o workflow já nesta entrega. |
| `code-review` | Achado `block` é defeito. Achado `warn` e linha do inventário são risco. A skill de revisão não reescreve o código. | Um PR que só usa RSA-2048 íntegro não pode ser narrado como defeito. | Uma frase na skill `code-review`. Quem aplica correção é a `crypto-audit`, e só no que a pessoa pedir. |

O `pull-request` copia achado `block` para Riscos e não descreve o PR como limpo. Aviso quântico entra em Riscos como risco de migração, não como defeito.

## Skill

Id `crypto-audit`. Sem `paths`. O nome cobre a revisão e o motor. Não promete correção sozinha. `description`: usar quando a mudança introduz ou altera primitiva criptográfica, ao revisar diff que tenha esse uso, e quando o gancho recusar uma escrita por criptografia fraca. Não usar para implementar feature, para calar achado verdadeiro, nem para migrar dado já gravado por conta própria.

Passos:

1. Rodar `python3 .cursor/hooks/crypto-audit.py`. No diff, `--range <base>...<head>`. Sem pack de linguagem em `.cursor/minions.json`, dizer isso numa linha e parar o motor. A orientação da skill, para arquivo que o agente está editando, continua valendo.
2. Sem achado, dizer isso numa linha e seguir.
3. Relatar regra, arquivo, linha, gravidade e a frase `replacement`. Não imprimir chave. Se o `secret-scan` também achou material naquele arquivo, seguir a skill `secret-scan` para o segredo e não repetir o valor.
4. Correção só no que a pessoa pediu. Código novo desta mudança, que ainda não gravou dado, troca pela API da tabela, na biblioteca que o arquivo já importa. Dado em repouso, token já emitido, peer de TLS e dependência nova: descrever o caminho (rehash no login, reler com o algoritmo antigo e gravar com o novo, janela em que os dois lados aceitam o protocolo) e parar.
5. No `code-review` e no `pull-request`, classificar como na seção Mecanismos.

`code` ganha uma frase: se a mudança introduz ou altera primitiva criptográfica, usar esta skill antes de concluir. `engineering.mdc` passa de seis para sete skills e ganha uma frase: o gancho aponta criptografia fraca; a skill explica e só troca o que a pessoa pediu.

## Gancho

`crypto-audit.py` lê JSON no stdin e devolve JSON no stdout, no mesmo contrato dos ganchos atuais. Modos: `pre-tool` e os modos de CLI `--range` e `--inventory`. Não há `before-shell`.

`pre-tool` olha o caminho. Extensão fora dos globs dos packs ativos segue direto. Não reescreve `updated_input`. Em `block`, se a pergunta 1 mantiver a recusa, a resposta é `permission: deny`. A mensagem cita a regra, o caminho e manda usar a skill. Em `warn`, a resposta é `permission: allow` com `agent_message`. Vários achados: o primeiro `block` decide a recusa; o texto diz quantos mais existem.

Timeout de 10 segundos. Se a pergunta 1 mantiver recusa, `failClosed: true`, pelo mesmo motivo do `secret-scan`: com `failClosed` desligado o Cursor deixa a escrita passar quando o script quebra. Se a pergunta 1 for só aviso, `failClosed: false`, porque um aviso não pode travar o agente quando o script cai.

O gancho não altera o arquivo.

## CI

O template roda o mesmo Python. Permissões `contents: read`. Sem comentário no pull request nesta entrega: o check e o resumo do job bastam. O scan do PR olha o intervalo, não o histórico inteiro. Exit code 1 quando existe achado `block`. Exit code 0 quando só há `warn`, e o resumo lista os avisos. Inventário não fica vermelho.

O workflow deste toolkit, se a pergunta 2 o ligar, ignora `scripts/fixtures/crypto-audit/`. Esse filtro é deste repositório, porque os fixtures são o caso positivo. O template que o sync leva ao projeto consumidor não traz esse ignore. Diretório de teste do projeto não entra em allowlist global, no mesmo critério do `secret-scan`.

A skill pergunta antes de copiar o template para `.github/workflows/` de um projeto.

## Falso positivo e allowlist

O motor ignora linha que é só comentário (`//`, `#`, `--`, `*`). Ignora a string JCA `RSA/ECB/OAEP...` na regra de ECB. Ignora `hashlib` com `usedforsecurity=False`. Ignora HMAC-SHA-1 na regra de bloqueio de SHA-1.

Marcador na mesma linha, `crypto-audit:allow`, com o motivo no comentário. Vale para o gancho e para o CI. Não reutiliza `gitleaks:allow`: o assunto é outro.

Allowlist do projeto, na raiz, arquivo `.crypto-audit-allow`: uma impressão digital por linha e um comentário com o motivo. A impressão é o hash de id da regra, caminho e linha, não o trecho de código. Mudou a linha, a impressão muda. O sync não cria nem apaga esse arquivo.

O agente só grava o marcador ou a impressão depois que a pessoa disser que aquele achado é intencional. Não usa allowlist para conseguir escrever.

Não há, nesta proposta, um interruptor que cale toda a classe quântica do repositório. Cada aviso se reconhece pela impressão. Isso evita silêncio acidental e pode gerar ruído num código cheio de RSA. A pergunta 3 registra essa escolha.

## Sync e packs

`core_files()` inclui `templates/crypto-audit.yml`. A skill, o motor e o `hooks.json` já entram pela caminhada de `.cursor/skills`, `.cursor/hooks` e `hooks.json`. `pack_files()` inclui `crypto-rules.toml` quando o arquivo existe, no caminho `.cursor/packs/<nome>/crypto-rules.toml`. Nome repetido com o núcleo ou com outro pack continua sendo erro.

O motor carrega o toml de cada pack listado em `.cursor/minions.json`, no campo `packs`. Regra de pack soma. Id repetido faz o scanner sair com erro.

O exemplo em `packs/_template/crypto-rules.toml.example` mostra `id`, `description`, `severity`, `pattern` e `replacement`. O guia diz para não editar a skill `crypto-audit` por causa de uma linguagem nova, e para não repetir um id que outro pack já usa.

O próximo sync substitui `hooks.json` do destino. Esse é o comportamento atual. Gancho que a pessoa tiver escrito no mesmo arquivo sai nessa substituição.

## Passos

1. Gravar o motor, os cinco `crypto-rules.toml`, o exemplo do `_template` e `scripts/test-crypto-audit.py`. Provar bloqueio, aviso, falso positivo conhecido, marcador, allowlist e inventário.
2. Registrar o gancho no `hooks.json` com `failClosed` conforme a pergunta 1.
3. Gravar a skill `crypto-audit` e o apontamento em `code`, `code-review` e `engineering.mdc`.
4. Atualizar `README.md`, `AGENTS.md`, `knowledge/INDEX.md`, `templates/AGENTS.project.md` e `packs/_template/README.md`.
5. Ensinar o sync a copiar o template e o `crypto-rules.toml` opcional. Estender `scripts/test-sync.sh`.
6. Gravar `templates/crypto-audit.yml`. Se a pergunta 2 ligar o CI aqui, gravar o mesmo workflow em `.github/workflows/crypto-audit.yml`, com o ignore dos fixtures.
7. Rodar `scripts/test-crypto-audit.py`, `scripts/test-secret-scan.py`, `scripts/test-model-cost-guard.py` e `scripts/test-sync.sh`.

## Como provar

`scripts/test-crypto-audit.py` termina com `crypto-audit: ok` e mostra:

- em fixture de cada linguagem, RSA abaixo de 2048, PKCS #1 v1.5 de cifragem, RSA sem padding, MD5 ou SHA-1 de assinatura, DES, ECB simétrico, IV literal, TLS anterior a 1.2, certificado sem verificação, DH abaixo de 2048, curva pequena e JWT `none` saem como `block`;
- RSA 2048, PKCS #1 v1.5 de assinatura, HMAC-SHA-1, CBC sem MAC, P-224 e RSA ou ECDSA de tamanho aceitável saem como `warn`, e o inventário marca `quantum: vulnerable` só na chave pública;
- `RSA/ECB/OAEPWithSHA-256AndMGF1Padding`, `hashlib.sha256`, `hashlib.md5(usedforsecurity=False)`, AES-GCM e bcrypt no piso não disparam bloqueio;
- linha com `crypto-audit:allow` e impressão listada em `.crypto-audit-allow` passam só aquele achado;
- a saída não contém material de chave, e os fixtures não trazem PEM;
- id repetido entre packs faz o scanner sair com erro;
- `--inventory` não devolve exit code de falha quando o único achado é quântico.

`scripts/test-sync.sh` mostra que o destino recebe o motor, a skill e `templates/crypto-audit.yml`, que um pack com `crypto-rules.toml` copia esse arquivo para `.cursor/packs/<nome>/`, e que sync sem esse arquivo no pack não cria regra. `scripts/test-secret-scan.py` continua em `secret-scan: ok`. `scripts/test-model-cost-guard.py` continua em `model-cost-guard: ok`.

Um plano com `Status: proposto` deixa `features.log` intocado.

## Riscos

Regex não vê tamanho de chave guardado noutra variável. Esse caso fica para a skill, como aviso de revisão, e o motor cala.

`failClosed` no portão de escrita trava o agente se o script quebrar, no cenário em que `block` recusa. O caminho rápido de allow e o teste do gancho existem para isso não ser o caso comum.

Falso positivo de ECB na string OAEP do Java, ou de MD5 num checksum, bloqueia trabalho legítimo se a exceção da seção de allowlist falhar. Esses dois casos têm teste próprio.

Aviso quântico em todo RSA e ECDSA pode cansar. Sem o interruptor de repositório, o alívio é a impressão digital, uma a uma.

Trocar OAEP por outro padding, ou bcrypt por outro KDF, quebra dado já gravado e peer que ainda fala o protocolo antigo. Por isso a skill não aplica essa troca sozinha.

Dois allowlists (`.secret-scan-allow` e `.crypto-audit-allow`) tratam assuntos diferentes. A skill não grava um no lugar do outro.

O próximo sync substitui `hooks.json` do destino. Projeto que editou esse arquivo perde a edição.

Adotar o CI num repositório que já usa DES ou TLS 1.0 deixa o check vermelho até a correção daquele intervalo. É o efeito esperado. Por isso o workflow não entra sozinho no projeto consumidor.

O gancho não roda se o workspace não for confiável. O README já diz isso para os ganchos atuais; a frase passa a valer também para este.

## Decisões

Proposta. Vale se o plano for aceito. As três perguntas em aberto ganham do texto daqui se a pessoa responder outra coisa.

- A skill é do núcleo, sétima skill, id `crypto-audit` em inglês e corpo em português.
- Um motor Python serve o gancho, o CLI e o CI. Sem Semgrep, sem rede, sem binário.
- Os cinco packs de linguagem levam `crypto-rules.toml`. Kotlin repete a regra JVM com outro id.
- Chave material continua só no `secret-scan`.
- RSA-2048 com OAEP ou PSS é aviso. Abaixo de 2048 é bloqueio. 3072 não é mitigação quântica.
- HMAC-SHA-1 é aviso. AES-GCM, ChaCha20-Poly1305 e SHA-256 ou mais não entram no inventário quântico.
- O gancho não olha `git commit` nem `git push`.
- A skill descreve a migração de dado já gravado e para. Não reescreve isso sozinha.
- Não há interruptor de repositório para a classe quântica. A impressão digital cala um achado.
- Esta entrega, depois de aceita, não sincroniza outro repositório.

## Perguntas em aberto

Se a linha virar `Status: aceito` sem resposta, a implementação usa o padrão recomendado de cada item.

1. No gancho, o conjunto `block` da tabela recusa a escrita (`failClosed: true`), e o resto só avisa. O outro caminho é aviso em tudo, com `failClosed: false`. Recomendado: recusar o `block`.
2. O CI fica só no template, e a skill pergunta antes de copiar para um projeto. O outro caminho é ligar o workflow também neste toolkit, com ignore de `scripts/fixtures/crypto-audit/`. Recomendado: só o template, porque o regex ainda vai errar e este repositório não é um produto com cifra própria.
3. O `--inventory` entra nesta entrega, como aviso, sem arquivo CycloneDX. O outro caminho é deixar o inventário para outro plano e implementar só a criptografia fraca clássica. Recomendado: incluir o inventário agora.

## Log

crypto-audit — A skill e o gancho apontam criptografia fraca e uso quântico-vulnerável e indicam a API de substituição; algoritmo e dado já gravado só mudam quando a pessoa pede.
