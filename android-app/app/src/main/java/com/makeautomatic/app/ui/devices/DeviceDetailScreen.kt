package com.makeautomatic.app.ui.devices

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel

@Composable
fun DeviceDetailScreen(
    deviceId: String,
    viewModel: DevicesViewModel = hiltViewModel(),
) {
    val telemetry by viewModel.telemetry.collectAsState()

    LaunchedEffect(deviceId) { viewModel.loadTelemetry(deviceId) }

    Column(modifier = Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text("Detalle de dispositivo", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
            Button(onClick = { viewModel.sendCommand(deviceId, "on") }, modifier = Modifier.weight(1f)) { Text("Encender") }
            Button(onClick = { viewModel.sendCommand(deviceId, "off") }, modifier = Modifier.weight(1f)) { Text("Apagar") }
            Button(onClick = { viewModel.sendCommand(deviceId, "restart") }, modifier = Modifier.weight(1f)) { Text("Reinicio") }
        }
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(telemetry) { point ->
                Card(modifier = Modifier.fillMaxWidth()) {
                    Column(modifier = Modifier.padding(10.dp)) {
                        Text(point.ts, style = MaterialTheme.typography.bodySmall)
                        Text("Status: ${point.status}")
                        Text(point.metrics.entries.joinToString { "${it.key}=${it.value}" })
                    }
                }
            }
        }
    }
}
