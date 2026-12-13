enum 50100 "BisView Risk Status"
{
    Extensible = true;

    value(0; "Ikke vurderet") { Caption = 'Ikke vurderet'; }
    value(1; Vurderet) { Caption = 'Vurderet'; }
    value(2; "Mangler CVR") { Caption = 'Mangler CVR'; }
    value(3; "Ikke i datasæt") { Caption = 'Ikke i datasæt'; }
}
