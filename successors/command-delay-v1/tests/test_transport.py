import unittest

from transport import DelayedCommand, HistoryCommand


class TransportTests(unittest.TestCase):
    def test_future_command_waits_and_fallback_has_priority(self):
        for transport in (DelayedCommand, HistoryCommand):
            q=transport(1,True)
            self.assertEqual(q.at(0,(3.,False)),0.)
            self.assertEqual(q.at(.5,(2.,False)),0.)
            self.assertEqual(q.at(1,(0.,True)),0.)
            self.assertEqual(q.at(1.5,None),0.)
            self.assertEqual(q.at(2,(-1.,False)),0.)
            self.assertEqual(q.at(2.5,None),0.)
            self.assertEqual(q.at(3,None),-1.)

    def test_fifo_delays_neutral_without_cancelling_inflight_commands(self):
        for transport in (DelayedCommand, HistoryCommand):
            q=transport(1,False)
            self.assertEqual(q.at(0,(3.,False)),0.)
            self.assertEqual(q.at(.5,(2.,False)),0.)
            self.assertEqual(q.at(1,(0.,True)),3.)
            self.assertEqual(q.at(1.5,None),2.)
            self.assertEqual(q.at(2,None),0.)
