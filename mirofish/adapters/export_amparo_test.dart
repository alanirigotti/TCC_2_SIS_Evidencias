import 'dart:convert';
import 'dart:io';

import 'package:amparo/features/scan/data/services/phishing_heuristic_service.dart';
import 'package:amparo/features/scan/presentation/pages/scan_result_page.dart';
import 'package:amparo/features/scan/presentation/services/decision_mediation_service.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  final root = Directory('experiments/mirofish_amparo');
  final scenarios =
      jsonDecode(
            File('${root.path}/scenarios/cenarios.json').readAsStringSync(),
          )
          as List<dynamic>;
  final exported = <Map<String, Object?>>[];

  for (final scenario in scenarios) {
    testWidgets('exporta e confere tela ${scenario['scenario_id']}', (
      tester,
    ) async {
      final result = const PhishingHeuristicService().analyze(
        scenario['url_test'] as String,
      );
      final mediation = const DecisionMediationService().mediate(result);
      expect(result.riskLevel?.name, scenario['expected_risk']);
      await tester.pumpWidget(
        MaterialApp(home: ScanResultPage(result: result)),
      );
      expect(find.text(mediation.title), findsOneWidget);
      expect(find.text(mediation.explanation), findsOneWidget);
      expect(find.text(mediation.uncertainty), findsOneWidget);
      for (final signal in mediation.plainSignals) {
        expect(find.text(signal.title), findsOneWidget);
        expect(find.text(signal.explanation), findsOneWidget);
      }
      expect(
        find.text('Abrir site'),
        result.canOpen ? findsOneWidget : findsNothing,
      );
      final alertText = [
        mediation.title,
        mediation.explanation,
        for (final signal in mediation.plainSignals) ...[
          signal.title,
          signal.explanation,
        ],
        mediation.uncertainty,
      ].join('\n');
      exported.add({
        'scenario_id': scenario['scenario_id'],
        'url_test': result.rawValue,
        'normalized_url': result.normalizedUrl,
        'risk_level': result.riskLevel?.name,
        'risk_label': result.riskLevel?.label,
        'score': result.score,
        'can_open': result.canOpen,
        'alert_text': alertText,
        'title': mediation.title,
        'explanation': mediation.explanation,
        'footer': mediation.uncertainty,
        'signals': result.signals.map((signal) => signal.toJson()).toList(),
        'evidence': result.evidence?.toJson(),
        'rule_set_version': PhishingHeuristicService.ruleSetVersion,
        'timestamp': result.scannedAt.toUtc().toIso8601String(),
        'screen_text_verified': true,
      });
    });
  }
  tearDownAll(() {
    if (exported.length != scenarios.length) return;
    const exportPath = String.fromEnvironment(
      'AMPARO_EXPORT_PATH',
      defaultValue:
          'experiments/mirofish_amparo/scenarios/classificacoes_amparo.json',
    );
    final file = File(exportPath);
    file.parent.createSync(recursive: true);
    file.writeAsStringSync(
      '${const JsonEncoder.withIndent('  ').convert(exported)}\n',
    );
  });
}
