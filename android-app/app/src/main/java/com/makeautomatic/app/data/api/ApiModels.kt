package com.makeautomatic.app.data.api

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

@Serializable
data class LoginRequestDto(
    val email: String,
    val password: String,
)

@Serializable
data class RefreshRequestDto(
    @SerialName("refresh_token") val refreshToken: String,
)

@Serializable
data class TokenResponseDto(
    @SerialName("access_token") val accessToken: String,
    @SerialName("refresh_token") val refreshToken: String,
)

@Serializable
data class MeDto(
    val id: String,
    val email: String,
    @SerialName("full_name") val fullName: String? = null,
    val roles: List<String> = emptyList(),
)

@Serializable
data class DeviceDto(
    val id: String,
    @SerialName("project_id") val projectId: String,
    val name: String,
    @SerialName("serial_number") val serialNumber: String,
    val type: String,
    val status: String,
)

@Serializable
data class TelemetryDto(
    val id: String,
    val ts: String,
    val status: String,
    val metrics: Map<String, Double> = emptyMap(),
)

@Serializable
data class CommandRequestDto(
    @SerialName("command_type") val commandType: String,
    val payload: Map<String, String> = emptyMap(),
)

@Serializable
data class LabMeasurementDto(
    val id: String,
    val name: String,
    val unit: String? = null,
    val value: Double,
    val sequence: Int,
)

@Serializable
data class LabTestDto(
    val id: String,
    @SerialName("project_id") val projectId: String,
    @SerialName("test_type") val testType: String,
    val instrument: String,
    val notes: String? = null,
    @SerialName("tested_at") val testedAt: String,
    val measurements: List<LabMeasurementDto> = emptyList(),
)

@Serializable
data class TicketDto(
    val id: String,
    @SerialName("project_id") val projectId: String,
    @SerialName("device_id") val deviceId: String? = null,
    val title: String,
    val description: String,
    val status: String,
    val priority: String,
)
