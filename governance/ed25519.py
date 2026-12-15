"""Exercise the OpenSSL 3 EVP verifier already linked by Linux CPython.

Only ephemeral test keys. No external commands, key import or private export.
"""
import ctypes as C
import ssl
import sys
import _ssl


class Unavailable(RuntimeError):
    pass


def backend():
    if not sys.platform.startswith('linux') or ssl.OPENSSL_VERSION_INFO[0]!=3:
        raise Unavailable('Requires reviewed Linux CPython OpenSSL 3 binding')
    try:
        lib=C.CDLL(_ssl.__file__)
        ptr=C.c_void_p
        buf=C.c_char_p
        size=C.c_size_t
        def bind(name,output,*types):
            f=getattr(lib,name)
            f.restype=output
            f.argtypes=types
        bind('EVP_PKEY_Q_keygen',ptr,ptr,buf,buf)
        bind('EVP_PKEY_get_raw_public_key',C.c_int,ptr,ptr,C.POINTER(size))
        bind('EVP_PKEY_new_raw_public_key_ex',ptr,ptr,buf,buf,buf,size)
        bind('EVP_PKEY_free',None,ptr)
        bind('EVP_MD_CTX_new',ptr)
        bind('EVP_MD_CTX_free',None,ptr)
        for mode in ('Sign','Verify'):
            bind('EVP_Digest'+mode+'Init',C.c_int,ptr,ptr,ptr,ptr,ptr)
        bind('EVP_DigestSign',C.c_int,ptr,ptr,C.POINTER(size),buf,size)
        bind('EVP_DigestVerify',C.c_int,ptr,buf,size,buf,size)
        return lib
    except (OSError,AttributeError) as exc:
        raise Unavailable('No reviewed EVP symbols') from exc


def require(ok):
    if not ok:
        raise ValueError('Ed25519 operation denied')


class TestIssuer:
    """Synthetic operator fixture, never passed to the verifier."""
    def __enter__(self):
        self.lib=backend()
        self.key=self.lib.EVP_PKEY_Q_keygen(None,None,b'ED25519')
        require(self.key)
        out=C.create_string_buffer(32)
        n=C.c_size_t(32)
        require(self.lib.EVP_PKEY_get_raw_public_key(self.key,out,C.byref(n))==1 and n.value==32)
        self.public=out.raw
        return self

    def __exit__(self,*args):
        self.lib.EVP_PKEY_free(self.key)
        self.key=None

    def sign(self,message):
        require(self.key)
        ctx=self.lib.EVP_MD_CTX_new()
        require(ctx)
        try:
            require(self.lib.EVP_DigestSignInit(ctx,None,None,None,self.key)==1)
            sig=C.create_string_buffer(64)
            n=C.c_size_t(64)
            require(self.lib.EVP_DigestSign(ctx,sig,C.byref(n),message,len(message))==1 and n.value==64)
            return sig.raw
        finally:
            self.lib.EVP_MD_CTX_free(ctx)


def verify(public,message,signature):
    require(type(message) is bytes)
    require(type(public)==bytes and len(public)==32 and type(signature)==bytes and len(signature)==64)
    lib=backend()
    key=lib.EVP_PKEY_new_raw_public_key_ex(None,b'ED25519',None,public,32)
    require(key)
    ctx=lib.EVP_MD_CTX_new()
    try:
        require(ctx and lib.EVP_DigestVerifyInit(ctx,None,None,None,key)==1)
        require(lib.EVP_DigestVerify(ctx,signature,64,message,len(message))==1)
    finally:
        lib.EVP_MD_CTX_free(ctx)
        lib.EVP_PKEY_free(key)
