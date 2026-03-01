package com.makeautomatic.app.ui.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.makeautomatic.app.domain.models.DashboardKpis
import com.makeautomatic.app.domain.repository.DeviceRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class DashboardViewModel @Inject constructor(
    private val deviceRepository: DeviceRepository,
) : ViewModel() {
    private val _kpis = MutableStateFlow(DashboardKpis(0, 0, 0, 0))
    val kpis: StateFlow<DashboardKpis> = _kpis.asStateFlow()

    fun load() {
        viewModelScope.launch {
            val devices = runCatching { deviceRepository.listDevices() }.getOrDefault(emptyList())
            val online = devices.count { it.status == "OK" }
            val warning = devices.count { it.status == "WARNING" || it.status == "ERROR" }
            val offline = devices.count { it.status == "OFFLINE" }
            _kpis.value = DashboardKpis(online, offline, warning, warning)
        }
    }
}
