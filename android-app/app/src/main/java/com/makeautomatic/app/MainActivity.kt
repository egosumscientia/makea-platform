package com.makeautomatic.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.runtime.Composable
import androidx.hilt.navigation.compose.hiltViewModel
import com.makeautomatic.app.ui.auth.AuthViewModel
import com.makeautomatic.app.ui.navigation.AppNavHost
import com.makeautomatic.app.ui.theme.MakeAutomaticTheme
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MakeAutomaticTheme {
                RootApp()
            }
        }
    }
}

@Composable
private fun RootApp(authViewModel: AuthViewModel = hiltViewModel()) {
    AppNavHost(authViewModel = authViewModel)
}
