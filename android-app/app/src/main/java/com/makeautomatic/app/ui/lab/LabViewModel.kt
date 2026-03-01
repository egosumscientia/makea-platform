package com.makeautomatic.app.ui.lab

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.makeautomatic.app.domain.models.LabTest
import com.makeautomatic.app.domain.repository.LabRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class LabViewModel @Inject constructor(
    private val repository: LabRepository,
) : ViewModel() {
    private val _tests = MutableStateFlow<List<LabTest>>(emptyList())
    val tests: StateFlow<List<LabTest>> = _tests.asStateFlow()

    fun load() {
        viewModelScope.launch {
            _tests.value = runCatching { repository.listLabTests() }.getOrDefault(emptyList())
        }
    }
}
