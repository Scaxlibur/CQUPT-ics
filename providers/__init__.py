from providers.basetype import ProviderBaseType
from providers.redrock import RedrockProvider
from providers.jwzxdirect import JWZXDirectProvider

providers: dict([(str, ProviderBaseType)])
providers = {
	"redrock": RedrockProvider,
	"jwzxdirect": JWZXDirectProvider
}
