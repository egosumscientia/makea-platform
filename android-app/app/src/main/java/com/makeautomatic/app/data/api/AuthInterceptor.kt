package com.makeautomatic.app.data.api

import com.makeautomatic.app.core.config.AppConfig
import com.makeautomatic.app.data.local.SessionStore
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json
import okhttp3.Interceptor
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.Response

class AuthInterceptor(
    private val sessionStore: SessionStore,
    private val json: Json,
) : Interceptor {
    private val refreshClient = OkHttpClient()
    private val jsonMediaType = "application/json".toMediaType()

    override fun intercept(chain: Interceptor.Chain): Response {
        val token = runBlocking { sessionStore.getAccessToken() }
        val request = if (token.isNullOrBlank()) {
            chain.request()
        } else {
            chain.request().newBuilder()
                .addHeader("Authorization", "Bearer $token")
                .build()
        }
        val response = chain.proceed(request)
        if (response.code != 401 || request.url.encodedPath.endsWith("/auth/refresh")) {
            return response
        }

        val refreshedToken = runBlocking { refreshAccessToken() } ?: return response
        response.close()

        val retryRequest = request.newBuilder()
            .header("Authorization", "Bearer $refreshedToken")
            .build()
        return chain.proceed(retryRequest)
    }

    private suspend fun refreshAccessToken(): String? {
        val refreshToken = sessionStore.getRefreshToken()
        if (refreshToken.isNullOrBlank()) {
            return null
        }

        val body = json.encodeToString(RefreshRequestDto(refreshToken)).toRequestBody(jsonMediaType)
        val request = Request.Builder()
            .url("${AppConfig.apiBaseUrl}auth/refresh")
            .post(body)
            .build()

        return runCatching {
            refreshClient.newCall(request).execute().use { response ->
                if (!response.isSuccessful) {
                    sessionStore.clear()
                    return null
                }

                val responseBody = response.body?.string() ?: return null
                val tokens = json.decodeFromString<TokenResponseDto>(responseBody)
                sessionStore.saveSession(tokens.accessToken, tokens.refreshToken)
                tokens.accessToken
            }
        }.getOrNull()
    }
}
