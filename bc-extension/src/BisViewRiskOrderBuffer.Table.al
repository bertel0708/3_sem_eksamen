table 50101 "BisView Risk Order Buffer"
{
    // Midlertidig tabel til forsideboksen "Ordrer hos risikoleverandører"
    Caption = 'Ordrer hos risikoleverandører';
    TableType = Temporary;
    DataClassification = SystemMetadata;

    fields
    {
        field(1; "Order No."; Code[20]) { Caption = 'Ordrenr.'; }
        field(2; "Vendor No."; Code[20]) { Caption = 'Leverandørnr.'; }
        field(3; "Vendor Name"; Text[100]) { Caption = 'Leverandør'; }
        field(4; Score; Integer) { Caption = 'Score'; }
        field(5; Farve; Text[10]) { Caption = 'Farve'; }
        field(6; "Order Date"; Date) { Caption = 'Ordredato'; }
        field(7; Amount; Decimal) { Caption = 'Beløb'; AutoFormatType = 1; }
        field(8; Risiko; Text[30]) { Caption = 'Risiko'; }
    }

    keys
    {
        key(PK; "Order No.") { Clustered = true; }
        key(Sortering; Score, "Order Date") { }
    }
}
