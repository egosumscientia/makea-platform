package com.makeautomatic.app.ui.auth

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.makeautomatic.app.core.utils.UiState
import com.makeautomatic.app.domain.models.UserProfile
import com.makeautomatic.app.domain.repository.AuthRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class AuthViewModel @Inject constructor(
    private val authRepository: AuthRepository,
) : ViewModel() {
    private val _loginState = MutableStateFlow<UiState<UserProfile>>(UiState.Idle)
    val loginState: StateFlow<UiState<UserProfile>> = _loginState.asStateFlow()

    fun login(email: String, password: String) {
        viewModelScope.launch {
            _loginState.value = UiState.Loading
            runCatching {
                authRepository.login(email, password)
                authRepository.me()
            }.onSuccess {
                _loginState.value = UiState.Success(it)
            }.onFailure {
                _loginState.value = UiState.Error(it.message ?: "Authentication error")
            }
        }
    }

    fun resetState() {
        _loginState.value = UiState.Idle
    }

    fun logout() {
        viewModelScope.launch {
            authRepository.logout()
            _loginState.value = UiState.Idle
        }
    }
}
