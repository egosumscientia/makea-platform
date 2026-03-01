package com.makeautomatic.app.domain.usecase

import com.makeautomatic.app.domain.models.AuthTokens
import com.makeautomatic.app.domain.repository.AuthRepository
import com.makeautomatic.app.domain.repository.DeviceRepository
import com.makeautomatic.app.domain.repository.LabRepository
import com.makeautomatic.app.domain.repository.TicketRepository
import javax.inject.Inject

class LoginUseCase @Inject constructor(private val authRepository: AuthRepository) {
    suspend operator fun invoke(email: String, password: String): AuthTokens = authRepository.login(email, password)
}

class LoadDevicesUseCase @Inject constructor(private val repository: DeviceRepository) {
    suspend operator fun invoke() = repository.listDevices()
}

class LoadLabTestsUseCase @Inject constructor(private val repository: LabRepository) {
    suspend operator fun invoke() = repository.listLabTests()
}

class LoadTicketsUseCase @Inject constructor(private val repository: TicketRepository) {
    suspend operator fun invoke() = repository.listTickets()
}
