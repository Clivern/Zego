# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Clients for external services, one module per service, such as stripe.py or slack.py.

A client wraps one service's API and reads its keys from the settings. Services call
clients. Routes never call a client directly.
"""
