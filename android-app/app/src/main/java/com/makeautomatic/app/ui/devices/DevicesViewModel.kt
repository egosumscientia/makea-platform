package com.makeautomatic.app.ui.devices

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.makeautomatic.app.domain.models.CommandRequest
import com.makeautomatic.app.domain.models.Device
import com.makeautomatic.app.domain.models.TelemetryPoint
import com.makeautomatic.app.domain.repository.DeviceRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class DevicesViewModel @Inject constructor(
    private val deviceRepository: DeviceRepository,
) : ViewModel() {
    private val _devices = MutableStateFlow<List<Device>>(emptyList())
    val devices: StateFlow<List<Device>> = _devices.asStateFlow()

    private val _telemetry = MutableStateFlow<List<TelemetryPoint>>(emptyList())
    val telemetry: StateFlow<List<TelemetryPoint>> = _telemetry.asStateFlow()

    fun loadDevices() {
        viewModelScope.launch {
            _devices.value = runCatching { deviceRepository.listDevices() }.getOrDefault(emptyList())
        }
    }

    fun loadTelemetry(deviceId: String) {
        viewModelScope.launch {
            _telemetry.value = runCatching { deviceRepository.getDeviceTelemetry(deviceId) }.getOrDefault(emptyList())
        }
    }

    fun sendCommand(deviceId: String, type: String) {
        viewModelScope.launch {
            runCatching { deviceRepository.sendCommand(deviceId, CommandRequest(type)) }
            loadTelemetry(deviceId)
        }
    }
}
