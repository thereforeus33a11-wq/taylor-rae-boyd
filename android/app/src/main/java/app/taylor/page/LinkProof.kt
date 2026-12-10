package app.taylor.page

import java.security.MessageDigest
import java.security.SecureRandom
import javax.crypto.Mac
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec
import javax.crypto.spec.SecretKeySpec

/**
 * How the app knows the thing on 127.0.0.1:8765 is his serve.py (review FIX3 N1). Pure Kotlin; serve.py's half is in
 * the request app__serve.py.md 8, with the same test vectors.
 *
 * Pairing, once: the owner runs `python serve.py --pair-app` and types its six words into the app.
 * - P = PBKDF2-HMAC-SHA256(norm(words), "taylor-app-link-v1", 200 000, 32 bytes): stretched, so a captured exchange
 *   can't be guessed cheaply.
 * - The app sends a fresh nonce a; serve.py answers its nonce s and serverTag = HMAC(P, "server|a|s").
 *   The server proves it knows the words first, so a squatter learns nothing it could crack.
 * - Only then the app sends appTag = HMAC(P, "app|s|a"). Both keep K = HMAC(P, "key|a|s"); nothing secret
 *   crosses the wire. The words are used up.
 * Every load after: the app sends a fresh 32-byte challenge c; serve.py answers HMAC(K, "serve.py|prove|c").
 */
object LinkProof {
    const val SALT = "taylor-app-link-v1"
    const val ITERATIONS = 200_000
    private val rng = SecureRandom()

    /** The words as typed, folded like hands/pair.py norm(): lower case, only letters, single spaces. */
    fun norm(text: String?): String = Regex("[a-z]+").findAll((text ?: "").lowercase()).joinToString(" ") { it.value }

    fun wordsOk(text: String?) = norm(text).split(" ").count { it.isNotEmpty() } == 6

    fun pairKey(words: String): ByteArray {
        val spec = PBEKeySpec(norm(words).toCharArray(), SALT.toByteArray(), ITERATIONS, 256)
        return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).encoded
    }

    fun mac(key: ByteArray, msg: String): String {
        val m = Mac.getInstance("HmacSHA256")
        m.init(SecretKeySpec(key, "HmacSHA256"))
        return m.doFinal(msg.toByteArray()).toHex()
    }

    fun serverTag(p: ByteArray, a: String, s: String) = mac(p, "server|$a|$s")
    fun appTag(p: ByteArray, a: String, s: String) = mac(p, "app|$s|$a")
    fun linkKey(p: ByteArray, a: String, s: String): ByteArray = mac(p, "key|$a|$s").hexToBytes()
    fun proof(k: ByteArray, challenge: String) = mac(k, "serve.py|prove|$challenge")

    /** Constant-time compare of two hex strings. */
    fun same(a: String?, b: String?): Boolean =
        a != null && b != null && MessageDigest.isEqual(a.lowercase().toByteArray(), b.lowercase().toByteArray())

    fun nonce(): String = ByteArray(32).also { rng.nextBytes(it) }.toHex()

    fun ByteArray.toHex() = joinToString("") { "%02x".format(it) }
    fun String.hexToBytes(): ByteArray = chunked(2).map { it.toInt(16).toByte() }.toByteArray()
}
