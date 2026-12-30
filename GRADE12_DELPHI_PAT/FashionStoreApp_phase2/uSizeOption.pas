unit uSizeOption;

interface

type
  // TSizeOption object - one size and its stock count for the item the
  // customer is currently looking at
  TSizeOption = class
  private
    fSizeName: String;
    fStockQty: Integer;
  public
    constructor Create(sSizeName: String; iStockQty: Integer);
    function GetSizeName: String;
    function GetStockQty: Integer;
  end;

implementation

constructor TSizeOption.Create(sSizeName: String; iStockQty: Integer);
begin
  fSizeName := sSizeName;
  fStockQty := iStockQty;
end;

function TSizeOption.GetSizeName: String;
begin
  Result := fSizeName;
end;

function TSizeOption.GetStockQty: Integer;
begin
  Result := fStockQty;
end;

end.
