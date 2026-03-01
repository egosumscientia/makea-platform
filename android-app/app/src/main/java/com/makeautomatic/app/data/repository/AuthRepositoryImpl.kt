package com.makeautomatic.app.data.repository

import com.makeautomatic.app.data.api.LoginRequestDto
import com.makeautomatic.app.data.api.MakeAutomaticApi
import com.makeautomatic.app.data.api.RefreshRequestDto
import com.makeautomatic.app.data.local.SessionStore
import com.makeautomatic.app.domain.models.AuthTokens
import com.makeautomatic.app.domain.models.UserProfile
import com.makeautomatic.app.domain.repository.AuthRepository
import javax.inject.Inject

class AuthRepositoryImpl @Inject constructor(
    private val api: MakeAutomaticApi,
    private val sessionStore: SessionStore,
) : AuthRepository {
    override suspend fun login(email: String, password: String): AuthTokens {
        val tokens = api.login(LoginRequestDto(email = email, password = password))
        sessionStore.saveSession(tokens.accessToken, tokens.refreshToken)
        return AuthTokens(tokens.accessToken, tokens.refreshToken)
    }

    override suspend fun refresh(refreshToken: String): AuthTokens {
        val tokens = api.refresh(RefreshRequestDto(refreshToken = refreshToken))
        sessionStore.saveSession(tokens.accessToken, tokens.refreshToken)
        return AuthTokens(tokens.accessToken, tokens.refreshToken)
    }

    override suspend fun me(): UserProfile {
        val me = api.me()
        return UserProfile(me.id, me.email, me.fullName, me.roles)
    }

    override suspend fun logout() {
        sessionStore.clear()
    }
}
