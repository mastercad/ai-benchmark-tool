<?php

class ReportController extends AbstractController {
  public function sales(Request $request) {
    $from = new \DateTime($request->query->get('from'));
    $to = new \DateTime($request->query->get('to'));
    $data = $this->getReportService()->getSales($from, $to);
    return $this->json($data);
  }

  public function visits(Request $request) {
    $from = new \DateTime($request->query->get('from'));
    $to = new \DateTime($request->query->get('to'));
    $data = $this->getReportService()->getVisits($from, $to);
    return $this->json($data);
  }
}
