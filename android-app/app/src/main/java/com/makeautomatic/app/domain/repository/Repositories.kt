package com.makeautomatic.app.domain.repository

import com.makeautomatic.app.domain.models.AuthTokens
import com.makeautomatic.app.domain.models.CommandRequest
import com.makeautomatic.app.domain.models.Device
import com.makeautomatic.app.domain.models.LabTest
import com.makeautomatic.app.domain.models.TelemetryPoint
import com.makeautomatic.app.domain.models.Ticket
import com.makeautomatic.app.domain.models.UserProfile

interface AuthRepository {
    suspend fun login(email: String, password: String): AuthTokens
    suspend fun refresh(refreshToken: String): AuthTokens
    suspend fun me(): UserProfile
    suspend fun logout()
}

interface DeviceRepository {
    suspend fun listDevices(): List<Device>
    suspend fun getDeviceTelemetry(deviceId: String): List<TelemetryPoint>
    suspend fun sendCommand(deviceId: String, command: CommandRequest)
}

interface LabRepository {
    suspend fun listLabTests(): List<LabTest>
}

interface TicketRepository {
    suspend fun listTickets(): List<Ticket>
}
