#include <simpleble/SimpleBLE.h>

#include <iostream>

using namespace std;
using namespace std::chrono_literals;

// Declare extern symbols
std::chrono::steady_clock::duration
    SimpleBLE::Config::SimpleBluez::connection_timeout;
std::chrono::steady_clock::duration
    SimpleBLE::Config::SimpleBluez::disconnection_timeout;

int main(int argc, char **argv) {
  SimpleBLE::Config::SimpleBluez::connection_timeout = 1s;
  SimpleBLE::Config::SimpleBluez::disconnection_timeout = 1s;

  cout << "Using " << SimpleBLE::get_simpleble_version() << " SimpleBLE"
       << endl;

  // This can take up to 25s, due to internal timeouts
  if (!SimpleBLE::Safe::Adapter::bluetooth_enabled().value_or(false)) {
    cout << "Bluetooth is not enabled" << endl;
    return EXIT_SUCCESS;
  } else {
    cout << "Bluetooth is enabled" << endl;
  }

  auto adapters = SimpleBLE::Adapter::get_adapters();
  if (adapters.empty()) {
    cout << "No Bluetooth adapters found" << endl;
  }

  for (auto &adapter : adapters) {
    cout << "Adapter: " << adapter.identifier() << " [" << adapter.address()
         << "]" << endl;
  }

  return EXIT_SUCCESS;
}
